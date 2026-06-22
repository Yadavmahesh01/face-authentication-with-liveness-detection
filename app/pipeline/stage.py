from enum import Enum

class PipelineStage(str,Enum):
    PASSIVE="PASSIVE"
    ACTIVE="ACTIVE"
    RECOGNITION="RECOGNITION"
    COMPLETED="COMPLETED"