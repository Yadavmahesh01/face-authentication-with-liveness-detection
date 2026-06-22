from app.pipeline.base_stage import BaseStage
from app.pipeline.context import PipelineContext


class MockPassiveStage(BaseStage):

    def execute(
        self,
        context: PipelineContext
    ) -> bool:

        print(
            "Running Passive Liveness..."
        )

        context.passive_verified = True

        return True


class MockActiveStage(BaseStage):

    def execute(
        self,
        context: PipelineContext
    ) -> bool:

        print(
            "Running Active Liveness..."
        )

        context.active_verified = True

        return True


class MockRecognitionStage(BaseStage):

    def execute(
        self,
        context: PipelineContext
    ) -> bool:

        print(
            "Running Face Recognition..."
        )

        context.recognition_verified = True

        return True