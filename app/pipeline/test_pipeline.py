from app.pipeline.context import PipelineContext

from app.pipeline.authentication_pipeline import (
    AuthenticationPipeline
)

from app.pipeline.mock_stages import (
    MockPassiveStage,
    MockActiveStage,
    MockRecognitionStage
)


context = PipelineContext(
    user_id=1
)

pipeline = AuthenticationPipeline(
    passive_stage=MockPassiveStage(),
    active_stage=MockActiveStage(),
    recognition_stage=MockRecognitionStage()
)

result = pipeline.run(
    context
)

print()

print(
    "FINAL RESULT:",
    result
)

print(
    "CURRENT STAGE:",
    context.current_stage
)