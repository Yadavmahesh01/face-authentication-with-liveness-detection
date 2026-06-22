from dataclasses import dataclass
from typing import Optional
from typing import Any

from app.pipeline.stage import PipelineStage


@dataclass
class PipelineContext:

    user_id: Optional[str] = None

    current_stage: PipelineStage = PipelineStage.PASSIVE

    passive_verified: bool = False

    active_verified: bool = False

    recognition_verified: bool = False

    face_data: Optional[Any] = None

    image_bytes: Optional[bytes] = None

    challenge: Optional[str] = None

    metadata: Optional[dict] = None