from multiprocessing import context

from app.pipeline.context import PipelineContext
from app.pipeline.stage import PipelineStage

from app.core.logger import get_logger


logger = get_logger(__name__)


class AuthenticationPipeline:

    def __init__(
        self,
        passive_stage,
        active_stage,
        recognition_stage
    ):

        self.passive_stage = passive_stage

        self.active_stage = active_stage

        self.recognition_stage = recognition_stage

    def run(
    self,
    context: PipelineContext
) -> bool:

        logger.info("Pipeline started")

    # ==========================
    # PASSIVE LIVENESS
    # ==========================

        context.current_stage = (
        PipelineStage.PASSIVE
    )

        print("\n======================")
        print("PASSIVE STARTED")
        print("======================")

        if not self.passive_stage.execute(
        context
    ):

            logger.warning(
            "Passive liveness failed"
        )

            print("PASSIVE FAILED")

            return False

        logger.info(
        "Passive liveness passed"
    )

        print("PASSIVE PASSED")

    # ==========================
    # ACTIVE LIVENESS
    # ==========================

        context.current_stage = (
        PipelineStage.ACTIVE
    )

        print("\n======================")
        print("ACTIVE STARTED")
        print("======================")

        if not self.active_stage.execute(
        context
    ):

            logger.warning(
            "Active liveness failed"
        )

            print("ACTIVE FAILED")

            return False

        logger.info(
        "Active liveness passed"
    )

        print("ACTIVE PASSED")

    # ==========================
    # RECOGNITION
    # ==========================

        context.current_stage = (
        PipelineStage.RECOGNITION
    )

        print("\n======================")
        print("RECOGNITION STARTED")
        print("======================")

        if not self.recognition_stage.execute(
        context
    ):

            logger.warning(
            "Recognition failed"
        )

            print("RECOGNITION FAILED")

            return False

        logger.info(
        "Recognition passed"
    )

        print("RECOGNITION PASSED")

    # ==========================
    # SUCCESS
    # ==========================

        context.current_stage = (
        PipelineStage.COMPLETED
    )

        logger.info(
        "Authentication successful"
    )

        print("\n======================")
        print("AUTHENTICATION SUCCESS")
        print("======================")

        return True