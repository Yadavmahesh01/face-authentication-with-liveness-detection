"""
ws_auth.py

WebSocket endpoint for browser-based face authentication.

Protocol
--------
Client → Server  (text/JSON)  : {"action": "init", "user_id": "<id>"}
                                 {"action": "restart"}
Client → Server  (binary)     : raw JPEG bytes, sent every ~100 ms
Server → Client  (text/JSON)  : state dict from WsAuthService

Authentication
--------------
JWT passed as query param `token` (browser WebSocket API cannot set
custom headers, so we use query params instead of Authorization headers).

Flow
----
1. Browser opens:  ws[s]://host/api/ws-auth/stream?token=<jwt>
   Server validates JWT before accepting the connection (close 4001 if invalid).
2. Browser sends:  {"action": "init", "user_id": "EMP001"}
3. Browser starts sending JPEG binary frames every 100 ms.
4. Server processes each frame and returns JSON state update.
5. stage == "DONE"   → browser redirects to dashboard
   stage == "FAILED" → browser shows error; user can restart
"""

import asyncio
import json
import logging
from typing import Optional

from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query
from jose import jwt, JWTError

from app.core.config import settings
from app.cv.active.ws_session_store import ws_session_store
from app.services.ws_auth_service import WsAuthService

logger = logging.getLogger(__name__)

router = APIRouter()

# -----------------------------------------------------------------------
# Service singleton – models loaded once on first request
# -----------------------------------------------------------------------
_service = None


def _get_service():
    global _service
    if _service is None:
        _service = WsAuthService()
    return _service


def _verify_jwt(token: str) -> Optional[dict]:
    try:
        return jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM],
        )
    except JWTError:
        return None


# -----------------------------------------------------------------------
# WebSocket endpoint
# -----------------------------------------------------------------------

@router.websocket("/stream")
async def ws_auth_stream(
    websocket: WebSocket,
    token: str = Query(...),
):
    # Validate token BEFORE accepting the connection
    payload = _verify_jwt(token)
    if payload is None:
        await websocket.close(code=4001, reason="Invalid or expired token")
        return

    employee_id = payload.get("sub")  

    await websocket.accept()
    logger.info("WS connected from %s", websocket.client)

    service = _get_service()
    session = ws_session_store.create()
    logger.info("WS session created: %s", session.session_id)

    try:
        # Send initial handshake
        await websocket.send_json({
            "stage":      "INIT",
            "session_id": session.session_id,
            "message":    "Connected. Send {\"action\":\"init\",\"user_id\":\"<id>\"}",
        })

        while True:
            msg = await websocket.receive()

            if msg["type"] == "websocket.disconnect":
                break

            if msg["type"] != "websocket.receive":
                continue

            # --------------------------------------------------------
            # TEXT message – control command
            # --------------------------------------------------------
            if msg.get("text"):
                try:
                    cmd = json.loads(msg["text"])
                except json.JSONDecodeError:
                    await websocket.send_json({"error": "Invalid JSON"})
                    continue

                action = cmd.get("action", "")

                if action == "init":

                  session.user_id = employee_id
                  session.stage = "PASSIVE"

                  logger.info(

                  "WS session %s → user %s",

                  session.session_id,

                  employee_id
)
                  await websocket.send_json({
                        "stage":               session.stage,
                        "session_id":          session.session_id,
                        "message":             f"Session started for {employee_id}. Hold still for passive liveness...",
                        "challenge":           None,
                        "all_challenges":      [],
                        "completed_challenges": [],
                        "passive_progress":    {
                            "frames":   0,
                            "required": 10,
                            "ratio":    0.0,
                        },
                        "success": None,
                    })

                elif action == "restart":
                    
                    ws_session_store.remove(session.session_id)
                    session = ws_session_store.create()
                    session.user_id = employee_id
                    session.stage = "PASSIVE"
                    logger.info(
                        "WS session restarted → %s (user=%s)",
                        session.session_id, session.user_id
                    )
                    await websocket.send_json({
                        "stage":      session.stage,
                        "session_id": session.session_id,
                        "message":    "Session restarted.",
                    })

                else:
                    await websocket.send_json({"error": f"Unknown action: {action}"})

            # --------------------------------------------------------
            # BINARY message – JPEG frame
            # --------------------------------------------------------
            elif msg.get("bytes"):
                if not session.user_id:
                    await websocket.send_json({
                        "error": "Send {action:init, user_id:<id>} first"
                    })
                    continue

                if session.stage in ("DONE", "FAILED"):
                    await websocket.send_json({
                        "stage":               session.stage,
                        "message":             "Session already complete. Perform final recognition to access dashboard." if session.stage == "DONE" else "Authentication failed. Please try again.",
                        "success":             session.stage == "DONE",
                        "challenge":           None,
                        "all_challenges":      session.challenges,
                        "completed_challenges": session.completed_challenges,
                        "time_left":           None,
                        "passive_progress":    None,
                        "user_id":             session.user_id,
                        "next_step":           "/dashboard" if session.stage == "DONE" else None,
                    })
                    continue

                # Run CPU-intensive processing in thread pool so the
                # event loop stays responsive for other connections
                state = await asyncio.get_event_loop().run_in_executor(
                    None,
                    service.process_frame,
                    session,
                    msg["bytes"],
                )
                await websocket.send_json(state)

    except WebSocketDisconnect:
        logger.info("WS disconnected: %s", session.session_id)

    except Exception as exc:
        logger.exception("WS error in session %s: %s", session.session_id, exc)
        try:
            await websocket.send_json({
                "stage":   "FAILED",
                "message": f"Server error: {exc}",
            })
        except Exception:
            pass

    finally:
        ws_session_store.remove(session.session_id)
        logger.info("WS session cleaned up: %s", session.session_id)
