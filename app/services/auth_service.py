from sqlalchemy.orm import Session
from datetime import datetime

from app.repositories.auth_repository import AuthRepository
from app.pipeline.context import PipelineContext
from app.pipeline.authentication_pipeline import AuthenticationPipeline
from app.pipeline.stages import (
PassiveStage,
ActiveStage,
RecognitionStage
)

from app.cv.engine.face_analysis_engine import (
FaceAnalysisEngine
)

from app.cv.passive.silent_face_detector import (
SilentFaceDetector
)

from app.cv.active.active_pipeline import (
ActivePipeline
)
from app.repositories.user_repository import (
    UserRepository
)
from app.cv.recognition.recognition_pipeline import (
RecognitionPipeline
)

from app.pipeline.stage import PipelineStage

class AuthService:


  def __init__(self):

    self.face_engine = FaceAnalysisEngine()

    self.passive_detector = (
        SilentFaceDetector()
    )

    self.active_pipeline = (
        ActivePipeline()
    )

    self.recognition_pipeline = (
        RecognitionPipeline()
    )

    self.passive_stage = (
        PassiveStage(
            self.face_engine,
            self.passive_detector
        )
    )

    self.active_stage = (
        ActiveStage(
            self.active_pipeline
        )
    )

    self.recognition_stage = (
        RecognitionStage(
            self.recognition_pipeline
        )
    )

    self.pipeline = (
        AuthenticationPipeline(
            passive_stage=self.passive_stage,
            active_stage=self.active_stage,
            recognition_stage=self.recognition_stage
        )
    )
    

  def authenticate(
    self,
    db: Session,
    user_id: str,
    image_bytes: bytes,
    challenge: str
):

    print(
        "\n========== AUTH START =========="
    )

    print(
        "USER =",
        user_id
    )

    print(
        "CHALLENGE =",
        challenge
    )
    user_repo = UserRepository(db)

    user = user_repo.get_by_employee_id(
    user_id
)

    if not user:

        return {
        "success": False,
        "message": "User Not Found"
    }

    if not user.approved:

        return {
        "success": False,
        "message": "User Not Approved"
    }

    if not user.face_registered:

        return {
        "success": False,
        "message": "Face Not Registered"
    }

    if not user.face_registered:

        return {
        "success": False,
        "message": "Inactive User"
    }
    context = PipelineContext(
        user_id=user_id,
        image_bytes=image_bytes,
        challenge=challenge
    )

    success = (
        self.pipeline.run(
            context
        )
    )

    result_str = (
        "SUCCESS"
        if success
        else "FAILED"
    )

    reason_str = None

    if not success:

        if (
            context.current_stage
            ==
            PipelineStage.PASSIVE
        ):

            reason_str = (
                "Passive Liveness Failed"
            )

        elif (
            context.current_stage
            ==
            PipelineStage.ACTIVE
        ):

            reason_str = (
                "Active Liveness Failed"
            )

        elif (
            context.current_stage
            ==
            PipelineStage.RECOGNITION
        ):

            reason_str = (
                "Recognition Failed"
            )

        else:

            reason_str = (
                "Authentication Failed"
            )

    repo = AuthRepository(db)

    repo.create_log(
        user_id=user_id,
        result=result_str,
        reason=reason_str
    )

    self.save_log(
        user_id=user_id,
        result=result_str
    )

    if success:

        print(
            "\n======================"
        )

        print(
            "AUTHENTICATION SUCCESS"
        )

        print(
            "======================\n"
        )

        return {

            "success": True,

            "authenticated": True,

            "user_id": user_id,

            "passive_liveness": True,

            "active_liveness": True,

            "recognized": True
        }

    stage_str = "unknown"

    if (
        context.current_stage
        ==
        PipelineStage.PASSIVE
    ):

        stage_str = "passive"

    elif (
        context.current_stage
        ==
        PipelineStage.ACTIVE
    ):

        stage_str = "active"

    elif (
        context.current_stage
        ==
        PipelineStage.RECOGNITION
    ):

        stage_str = "recognition"

    print(
        "AUTH FAILED"
    )

    print(
        "FAILED STAGE =",
        stage_str
    )

    print(
        "======================\n"
    )

    return {

        "success": False,

        "stage": stage_str,

        "message": reason_str
    }

  def save_log(
    self,
    user_id,
    result
):

    with open(
        "storage/logs/auth.log",
        "a",
        encoding="utf-8"
    ) as file:

        file.write(

            f"{datetime.now()} | "

            f"{user_id} | "

            f"{result}\n"
        )

