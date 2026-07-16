"""
ws_auth_service.py

WebSocket per-frame processor.

Pipeline stages (in order):
──────────────────────────────────────────────────────────────────
  IDENTITY    Face match against the registered signup photo.
              Runs on the FIRST frame that contains a detected face.
              PASS  → move to PASSIVE
              FAIL  → stage = FAILED, message = "face did not match"

  PASSIVE     Silent Face Anti-Spoofing across 5–10 frames.
              SPOOF early  (≥5 frames, ≥80% fake)  → FAILED
              SPOOF full   (≥10 frames, real < 70%) → FAILED
              PASS         (≥10 frames, real ≥ 70%) → move to ACTIVE

  ACTIVE      Three random gesture challenges (BLINK, SMILE, TURN, NOD).
              Each challenge has a 15-second window.
              All three must pass → move to DONE
              Any timeout → FAILED

  DONE / FAILED  Terminal states.
──────────────────────────────────────────────────────────────────

The service is stateless — all per-user state lives in WsSession.
"""

import cv2
import numpy as np
from typing import Optional, Dict, Any

from app.core.database import SessionLocal
from app.repositories.user_repository import UserRepository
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

    def __init__(self) -> None:

        print("[WsAuthService] Service Created")

        self.face_engine = None

        self.passive_detector = None

        self.active_verifier = None

        self.recognition_pipeline = None

        self.challenge_manager = None

        
        print("[WsAuthService] Ready.")
    def get_face_engine(self) -> FaceAnalysisEngine:

      if self.face_engine is None:

         print("Loading FaceAnalysisEngine...")

         self.face_engine = FaceAnalysisEngine()

      return self.face_engine
    
    def get_recognition_pipeline(self) -> RecognitionPipeline:

      if self.recognition_pipeline is None:

         print("Loading RecognitionPipeline...")

         self.recognition_pipeline = RecognitionPipeline()

      return self.recognition_pipeline
    
    def get_passive_detector(self) -> SilentFaceDetector:

      if self.passive_detector is None:

         print("Loading SilentFaceDetector...")

         self.passive_detector = SilentFaceDetector()

      return self.passive_detector
    
    def get_active_verifier(self) -> FrameActiveVerifier:

      if self.active_verifier is None:

         print("Loading FrameActiveVerifier...")

         self.active_verifier = FrameActiveVerifier()

      return self.active_verifier
    
    def get_challenge_manager(self) -> ChallengeManager:

      if self.challenge_manager is None:

         print("Loading ChallengeManager...")

         self.challenge_manager = ChallengeManager()

      return self.challenge_manager
    # ──────────────────────────────────────────────────────────────
    # Public entry point — called for every WebSocket binary message
    # ──────────────────────────────────────────────────────────────

    def process_frame(self, session: WsSession, frame_bytes: bytes) -> Dict[str, Any]:
        frame = self._decode(frame_bytes)
        if frame is None:
            return self._state(session, message="Failed to decode frame")

        face_engine = self.get_face_engine()

        face_data = face_engine.analyze(frame)
        if not face_data.face_detected:
            return self._state(session, message="No face detected – look straight at camera")

        if session.stage == "PASSIVE":
            return self._passive(session, frame, face_data)

        if session.stage == "ACTIVE":
            return self._active(session, face_data)

        if session.stage == "RECOGNITION":
            return self._recognition(session, face_data)

        # DONE / FAILED
        return self._state(session, message="Session complete")

    # ──────────────────────────────────────────────────────────────
    # STAGE 1 — IDENTITY
    # Compare the current webcam face against the registered photo.
    # Runs once on the first frame. Instant pass or instant fail.
    # ──────────────────────────────────────────────────────────────

    def _recognition(self, session: WsSession, face_data) -> dict:
        uid = session.user_id

        stored_embedding = self._load_embedding_from_db(uid)

        if stored_embedding is None:
            print(f"[Recognition] No registered face for {uid}")
            session.stage = "FAILED"
            return self._state(
                session,
                message="Face is not registered for this employee. Please enroll first.",
                success=False,
            )

        pipeline = self.get_recognition_pipeline()

        res = pipeline.verify(
    stored_embedding,
    face_data.face_crop
)

        matched = res.get(
    "matched",
    False
)

        best_dist = res.get(
         "distance",
          1.0
        )

        print(
            f"[Recognition] user={uid}  matched={matched}  "
            f"best_dist={best_dist:.4f}"
        )

        if not matched:
            session.stage = "FAILED"
            return self._state(
                session,
                message=(
                    "Face did not match the registered user. "
                    "Please ensure you are the account holder and try again."
                ),
                success=False,
            )

        session.stage = "DONE"
        return self._state(
            session,
            message="Identity verified. Authentication complete.",
            success=True,
        )

    # ──────────────────────────────────────────────────────────────
    # STAGE 2 — PASSIVE LIVENESS
    # Silent Face Anti-Spoofing across 5–10 frames.
    # ──────────────────────────────────────────────────────────────

    def _passive(self, session: WsSession, full_frame: np.ndarray, face_data) -> dict:
        detector = self.get_passive_detector()

        result = detector.predict(full_frame)

        session.passive_total += 1
        if result["is_real"]:
            session.passive_real += 1

        spoof_ratio = 1.0 - session.passive_ratio
        print(
            f"[Passive] frame={session.passive_total} "
            f"is_real={result['is_real']} conf={result['confidence']:.3f} "
            f"real={session.passive_real}/{session.passive_total} "
            f"spoof={spoof_ratio:.2f}"
        )

        if session.passive_spoof_detected():
            session.stage = "FAILED"
            fake_count = session.passive_total - session.passive_real
            print(f"[Passive] SPOOF DETECTED  fake={fake_count}/{session.passive_total}")
            return self._state(
                session,
                message=(
                    f"Spoof detected — {fake_count}/{session.passive_total} frames "
                    "were classified as fake. Please use a real face."
                ),
                success=False,
            )

        if session.passive_ready():
            manager = self.get_challenge_manager()
            session.challenges = manager.get_three_challenges()
            session.current_challenge_idx = 0
            session.stage = "ACTIVE"
            session.begin_challenge(face_data)
            first = session.challenges[0]
            print(f"[Passive] PASSED → challenges={session.challenges}")
            return self._state(
                session,
                message=f"Liveness verified! First challenge: {first}",
            )

        return self._state(
            session,
            message="Hold still – verifying liveness…",
            passive_progress={
                "frames":      session.passive_total,
                "required":    PASSIVE_REQUIRED_FRAMES,
                "real":        session.passive_real,
                "fake":        session.passive_total - session.passive_real,
                "ratio":       round(session.passive_ratio, 2),
                "spoof_ratio": round(spoof_ratio, 2),
            },
        )

    # ──────────────────────────────────────────────────────────────
    # STAGE 3 — ACTIVE LIVENESS (gesture challenges)
    # ──────────────────────────────────────────────────────────────

    def _active(self, session: WsSession, face_data) -> dict:
        challenge = session.current_challenge
        session.add_face_data(face_data)

        if session.challenge_timed_out:
            session.stage = "FAILED"
            print(f"[Active] {challenge} TIMED OUT")
            return self._state(
                session,
                message=f"Challenge {challenge} timed out. Please try again.",
                success=False,
            )
        verifier = self.get_active_verifier()
        passed = verifier.verify(
            challenge,
            session.face_history(),
            session.start_nose,
            session.start_left_eye,
            session.start_right_eye,
        )

        if passed:
            session.advance_challenge()
            print(f"[Active] {challenge} PASSED")

            if session.current_challenge_idx >= len(session.challenges):
                session.stage = "RECOGNITION"
                session.frame_buffer.clear()
                print("[Active] All challenges passed -> RECOGNITION")
                return self._state(
                    session,
                    message="Liveness verified. Looking for your registered face...",
                )

            next_challenge = session.current_challenge
            session.begin_challenge(face_data)
            print(f"[Active] Next challenge: {next_challenge}")
            return self._state(
                session,
                message=f"✓ {challenge} passed! Next: {next_challenge}",
            )

        return self._state(session, message=f"Perform: {challenge}")

    # ──────────────────────────────────────────────────────────────
    # Helpers
    # ──────────────────────────────────────────────────────────────

    

    def _load_embedding_from_db(
    self,
    user_id: str
):

     db = SessionLocal()

     try:

        repo = UserRepository(db)

        user = repo.get_by_employee_id(user_id)

        if (
            user is None or
            user.face_embedding is None
        ):
            return None

        return np.frombuffer(
            user.face_embedding,
            dtype=np.float32
        )

     finally:

        db.close()

    @staticmethod
    def _decode(frame_bytes: bytes):
        arr = np.frombuffer(frame_bytes, dtype=np.uint8)
        return cv2.imdecode(arr, cv2.IMREAD_COLOR)


    @staticmethod
    def _state(
        session: WsSession,
        message: str = "",
        passive_progress: Optional[dict] = None,
        success: Optional[bool] = None,
    ) -> dict:
        state = {
            "stage":                session.stage,
            "message":              message,
            "challenge":            session.current_challenge,
            "time_left":            round(session.challenge_time_remaining, 1)
                                    if session.stage == "ACTIVE" else None,
            "passive_progress":     passive_progress,
            "all_challenges":       session.challenges,
            "completed_challenges": session.completed_challenges,
            "success":              success,
            "user_id":              session.user_id,
        }
        
        if session.stage == "DONE":
            state["next_step"] = "/dashboard"
            state["next_action"] = "Open dashboard"
        
        return state
