from datetime import datetime
from typing import Optional

from sqlalchemy.orm import Session
from app.core.config import settings

from app.core.security import (
    create_access_token,
    create_refresh_token,
)

from app.repositories.auth_repository import AuthRepository
from app.repositories.user_repository import UserRepository

from app.pipeline.context import PipelineContext
from app.pipeline.authentication_pipeline import AuthenticationPipeline
from app.pipeline.stage import PipelineStage
from app.pipeline.stages import (
    PassiveStage,
    ActiveStage,
    RecognitionStage,
)

from app.cv.engine.face_analysis_engine import FaceAnalysisEngine
from app.cv.passive.silent_face_detector import SilentFaceDetector
from app.cv.active.active_pipeline import ActivePipeline
from app.cv.recognition.recognition_pipeline import RecognitionPipeline


class AuthService:
    """
    Production Authentication Service

    Responsibilities
    ----------------
    1. Validate user
    2. Build authentication pipeline lazily
    3. Execute authentication pipeline
    4. Store authentication logs
    5. Generate JWT tokens
    """

    def __init__(self):

        # Lazy loaded pipeline
        self.pipeline: Optional[AuthenticationPipeline] = None

    # ---------------------------------------------------------
    # Lazy Load Authentication Pipeline
    # ---------------------------------------------------------

    def get_pipeline(self) -> AuthenticationPipeline:

        if self.pipeline is not None:
            return self.pipeline

        print("=" * 60)
        print("Loading Authentication Pipeline...")
        print("=" * 60)

        # -----------------------------
        # Face Analysis
        # -----------------------------

        face_engine = FaceAnalysisEngine()

        # -----------------------------
        # Passive Liveness
        # -----------------------------

        passive_detector = SilentFaceDetector()

        # -----------------------------
        # Active Liveness
        # -----------------------------

        active_pipeline = ActivePipeline()

        # -----------------------------
        # Face Recognition
        # -----------------------------

        recognition_pipeline = RecognitionPipeline()

        # -----------------------------
        # Pipeline Stages
        # -----------------------------

        passive_stage = PassiveStage(
            face_engine,
            passive_detector,
        )

        active_stage = ActiveStage(
            active_pipeline,
        )

        recognition_stage = RecognitionStage(
            recognition_pipeline,
        )

        # -----------------------------
        # Authentication Pipeline
        # -----------------------------

        self.pipeline = AuthenticationPipeline(
            passive_stage=passive_stage,
            active_stage=active_stage,
            recognition_stage=recognition_stage,
        )

        print("=" * 60)
        print("Authentication Pipeline Loaded")
        print("=" * 60)

        return self.pipeline 

        # ---------------------------------------------------------
    # Authenticate User
    # ---------------------------------------------------------

    def authenticate(
        self,
        db: Session,
        user_id: str,
        image_bytes: bytes,
        challenge: str,
    ) -> dict:

        print("\n" + "=" * 60)
        print("Authentication Started")
        print("=" * 60)

        print(f"User ID   : {user_id}")
        print(f"Challenge : {challenge}")

        # -------------------------------------------------
        # Load User
        # -------------------------------------------------

        user_repo = UserRepository(db)

        user = user_repo.get_by_employee_id(user_id)

        if user is None:

            return {
                "success": False,
                "message": "User not found"
            }

        # -------------------------------------------------
        # User Validation
        # -------------------------------------------------

        if not user.approved:

            return {
                "success": False,
                "message": "User not approved"
            }

        if not user.active:

            return {
                "success": False,
                "message": "Inactive user"
            }

        if not user.face_registered:

            return {
                "success": False,
                "message": "Face not registered"
            }

        # -------------------------------------------------
        # Build Pipeline Context
        # -------------------------------------------------

        context = PipelineContext(

            user_id=user_id,

            image_bytes=image_bytes,

            challenge=challenge

        )

        # -------------------------------------------------
        # Run Authentication Pipeline
        # -------------------------------------------------

        pipeline = self.get_pipeline()

        success = pipeline.run(context)

        result = "SUCCESS" if success else "FAILED"

        failure_reason = None

        if not success:

            if context.current_stage == PipelineStage.PASSIVE:

                failure_reason = "Passive Liveness Failed"

            elif context.current_stage == PipelineStage.ACTIVE:

                failure_reason = "Active Liveness Failed"

            elif context.current_stage == PipelineStage.RECOGNITION:

                failure_reason = "Face Recognition Failed"

            else:

                failure_reason = "Authentication Failed"

        # -------------------------------------------------
        # Save Authentication Log
        # -------------------------------------------------

        repo = AuthRepository(db)

        repo.create_log(

            user_id=user_id,

            result=result,

            reason=failure_reason

        )
                # -------------------------------------------------
        # Authentication Successful
        # -------------------------------------------------

        if success:

            print("\n" + "=" * 60)
            print("Authentication Successful")
            print("=" * 60)

            access_token = create_access_token(
                {
                    "sub": user.employee_id,
                    "employee_id": user.employee_id,
                    "role": user.role,
                    "redirect": "/dashboard",
                }
            )

            refresh_token = create_refresh_token(
                {
                    "sub": user.employee_id,
                    "employee_id": user.employee_id,
                }
            )

            return {

                "success": True,

                "authenticated": True,

                "access_token": access_token,

                "refresh_token": refresh_token,

                "token_type": "Bearer",

                "user": {

                    "employee_id": user.employee_id,

                    "role": user.role

                }

            }

        # -------------------------------------------------
        # Authentication Failed
        # -------------------------------------------------

        stage = "unknown"

        if context.current_stage == PipelineStage.PASSIVE:

            stage = "passive"

        elif context.current_stage == PipelineStage.ACTIVE:

            stage = "active"

        elif context.current_stage == PipelineStage.RECOGNITION:

            stage = "recognition"

        print("\n" + "=" * 60)
        print("Authentication Failed")
        print("=" * 60)
        print(f"Failed Stage : {stage}")
        print(f"Reason       : {failure_reason}")

        return {

            "success": False,

            "authenticated": False,

            "stage": stage,

            "message": failure_reason

        }

    # ---------------------------------------------------------
    # Optional File Logger
    # ---------------------------------------------------------

    def save_log(
        self,
        user_id: str,
        result: str,
    ) -> None:

        """
        Optional text log.

        Currently authentication logs are already stored in the database
        using AuthRepository.create_log().

        If you don't need file-based logging,
        you can safely remove this method.
        """

        with open(
            settings.LOG_PATH,
            "a",
            encoding="utf-8",
        ) as file:

            file.write(
                f"{datetime.now()} | {user_id} | {result}\n"
            )