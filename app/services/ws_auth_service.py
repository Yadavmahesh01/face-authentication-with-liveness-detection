"""
ws_auth_service.py

Stateless per-frame processor for the WebSocket authentication flow.

For every JPEG frame received over the WebSocket:
  1. Decode JPEG → BGR numpy frame
  2. Run FaceAnalysisEngine → FaceData (landmarks, nose, eyes, face crop)
  3. Route to the active pipeline stage in the session state machine
  4. Return a JSON-serialisable state dict

The service holds no per-user state; all state lives in WsSession.

Stage machine
-------------
PASSIVE     → collect frames, run SilentFaceDetector on FULL frame,
              accumulate real/total counts, pass when ratio ≥ 70 % over 10 frames
ACTIVE      → accumulate FaceData in buffer, run FrameActiveVerifier against
              the buffer after each frame, advance on pass or timeout on fail
RECOGNITION → run face recognition on the current frame, set DONE or FAILED
DONE/FAILED → echo final state, no further processing
"""

import cv2
import numpy as np
from pathlib import Path
from typing import Optional

from app.cv.engine.face_analysis_engine import FaceAnalysisEngine
from app.cv.passive.silent_face_detector import SilentFaceDetector
from app.cv.active.frame_active_verifier import FrameActiveVerifier
from app.cv.active.ws_session_store import (
    WsSession,
    PASSIVE_REQUIRED_FRAMES,
    PASSIVE_EARLY_FRAMES,
)
from app.cv.recognition.recognition_pipeline import RecognitionPipeline
from app.cv.active.challenge_manager import ChallengeManager


class WsAuthService:

    def __init__(self):
        print("[WsAuthService] Initialising models…")
        self.face_engine         = FaceAnalysisEngine()
        self.passive_detector    = SilentFaceDetector()   # models pre-loaded here
        self.active_verifier     = FrameActiveVerifier()
        self.recognition_pipeline = RecognitionPipeline()
        self.challenge_manager   = ChallengeManager()
        self.embeddings_dir      = Path("storage/embeddings/faces")
        print("[WsAuthService] Ready.")

    # ------------------------------------------------------------------
    # Public entry point – one call per WebSocket binary message
    # ------------------------------------------------------------------

    def process_frame(self, session: WsSession, frame_bytes: bytes) -> dict:
        """
        Decode one JPEG frame and advance the session state machine.
        Returns a state dict sent back to the browser as JSON.
        """
        frame = self._decode(frame_bytes)
        if frame is None:
            return self._state(session, message="Failed to decode frame")

        # Run MediaPipe face landmark analysis
        face_data = self.face_engine.analyze(frame)
        if not face_data.face_detected:
            return self._state(session, message="No face detected – look straight at camera")

        # Route to current stage
        if session.stage == "PASSIVE":
            return self._passive(session, frame, face_data)

        if session.stage == "ACTIVE":
            return self._active(session, face_data)

        if session.stage == "RECOGNITION":
            return self._recognition(session, face_data)

        # DONE / FAILED – echo last state
        return self._state(session, message="Session complete")

    # ------------------------------------------------------------------
    # PASSIVE stage
    # ------------------------------------------------------------------

    def _passive(self, session: WsSession, full_frame: np.ndarray, face_data) -> dict:
        """
        Run SilentFaceDetector on the FULL frame.

        Decision logic after each frame:
          - SPOOF (early):  ≥ 5 frames evaluated AND ≥ 80% are fake → FAILED immediately
          - SPOOF (full):   ≥ 10 frames evaluated AND real ratio < 70%  → FAILED
          - PASS:           ≥ 10 frames evaluated AND real ratio ≥ 70%  → move to ACTIVE
          - PENDING:        not enough frames yet → keep collecting
        """
        result = self.passive_detector.predict(full_frame)

        session.passive_total += 1
        if result["is_real"]:
            session.passive_real += 1

        spoof_ratio = 1.0 - session.passive_ratio
        print(
            f"[Passive] frame={session.passive_total} "
            f"is_real={result['is_real']} conf={result['confidence']:.3f} "
            f"real={session.passive_real}/{session.passive_total} "
            f"spoof_ratio={spoof_ratio:.2f}"
        )

        # ── Spoof detected ───────────────────────────────────────────────
        if session.passive_spoof_detected():
            session.stage = "FAILED"
            print(
                f"[Passive] SPOOF DETECTED  "
                f"real={session.passive_real}/{session.passive_total}"
            )
            return self._state(
                session,
                message=(
                    f"Spoof detected! "
                    f"({session.passive_total - session.passive_real}"
                    f"/{session.passive_total} frames were fake). "
                    "Please use a real face."
                ),
                success=False,
            )

        # ── Liveness passed ──────────────────────────────────────────────
        if session.passive_ready():
            session.challenges = self.challenge_manager.get_three_challenges()
            session.current_challenge_idx = 0
            session.stage = "ACTIVE"
            session.begin_challenge(face_data)

            first = session.challenges[0]
            print(f"[Passive] PASSED → challenges={session.challenges}")
            return self._state(
                session,
                message=f"Liveness verified! First challenge: {first}",
            )

        # ── Still collecting ─────────────────────────────────────────────
        # Show how many frames remain before a decision can be made
        frames_needed = max(
            PASSIVE_REQUIRED_FRAMES - session.passive_total,
            PASSIVE_EARLY_FRAMES    - session.passive_total,
        )
        frames_needed = max(0, frames_needed)

        return self._state(
            session,
            message="Hold still – verifying liveness…",
            passive_progress={
                "frames":        session.passive_total,
                "required":      PASSIVE_REQUIRED_FRAMES,
                "real":          session.passive_real,
                "fake":          session.passive_total - session.passive_real,
                "ratio":         round(session.passive_ratio, 2),
                "spoof_ratio":   round(spoof_ratio, 2),
            },
        )

    # ------------------------------------------------------------------
    # ACTIVE stage
    # ------------------------------------------------------------------

    def _active(self, session: WsSession, face_data) -> dict:
        challenge = session.current_challenge

        # Accumulate frame
        session.add_face_data(face_data)

        # Timeout guard
        if session.challenge_timed_out:
            session.stage = "FAILED"
            print(f"[Active] {challenge} TIMED OUT")
            return self._state(
                session,
                message=f"Challenge {challenge} timed out. Please try again.",
                success=False,
            )

        # Verify against the buffer so far
        passed = self.active_verifier.verify(
            challenge,
            session.face_history(),
            session.start_nose,
            session.start_left_eye,
            session.start_right_eye,
        )

        if passed:
            session.advance_challenge()
            print(f"[Active] {challenge} PASSED")

            # All 3 challenges done?
            if session.current_challenge_idx >= len(session.challenges):
                session.stage = "RECOGNITION"
                session.frame_buffer.clear()
                print("[Active] All challenges passed → RECOGNITION")
                return self._state(
                    session,
                    message="All challenges passed! Running face recognition…",
                )

            # Start next challenge – capture new reference pose
            next_challenge = session.current_challenge
            session.begin_challenge(face_data)
            print(f"[Active] Next challenge: {next_challenge}")
            return self._state(
                session,
                message=f"✓ {challenge} passed! Next: {next_challenge}",
            )

        return self._state(
            session,
            message=f"Perform: {challenge}",
        )

    # ------------------------------------------------------------------
    # RECOGNITION stage
    # ------------------------------------------------------------------

    def _recognition(self, session: WsSession, face_data) -> dict:
        uid = session.user_id
        if not uid:
            session.stage = "FAILED"
            return self._state(session, message="No user ID in session", success=False)

        embeddings = self._load_embeddings(uid)
        if not embeddings:
            session.stage = "FAILED"
            return self._state(
                session,
                message="No registered face found for this user",
                success=False,
            )

        matched = False
        best_dist = float("inf")
        for stored in embeddings:
            res = self.recognition_pipeline.verify(stored, face_data.face_crop)
            if res.get("matched", False):
                matched = True
            d = res.get("distance", float("inf"))
            if d < best_dist:
                best_dist = d

        print(f"[Recognition] matched={matched} best_dist={best_dist:.4f}")

        if matched:
            session.stage = "DONE"
            return self._state(
                session,
                message="Authentication successful! Welcome.",
                success=True,
            )

        session.stage = "FAILED"
        return self._state(
            session,
            message=f"Face not recognised (distance={best_dist:.3f}). Please try again.",
            success=False,
        )

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _decode(frame_bytes: bytes):
        arr = np.frombuffer(frame_bytes, dtype=np.uint8)
        return cv2.imdecode(arr, cv2.IMREAD_COLOR)

    def _load_embeddings(self, user_id: str) -> list:
        embs = []
        old = self.embeddings_dir / f"{user_id}.npy"
        if old.exists():
            embs.append(np.load(str(old)))
        for i in (1, 2, 3):
            p = self.embeddings_dir / f"{user_id}_{i}.npy"
            if p.exists():
                embs.append(np.load(str(p)))
        return embs

    @staticmethod
    def _state(
        session: WsSession,
        message: str = "",
        passive_progress: Optional[dict] = None,
        success: Optional[bool] = None,
    ) -> dict:
        return {
            "stage":               session.stage,
            "message":             message,
            "challenge":           session.current_challenge,
            "time_left":           round(session.challenge_time_remaining, 1)
                                   if session.stage == "ACTIVE" else None,
            "passive_progress":    passive_progress,
            "all_challenges":      session.challenges,
            "completed_challenges": session.completed_challenges,
            "success":             success,
            "user_id":             session.user_id,
        }
