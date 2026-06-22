from abc import ABC
from abc import abstractmethod

from app.pipeline.context import PipelineContext


class BaseStage(ABC):

    @abstractmethod
    def execute(
        self,
        context: PipelineContext
    ) -> bool:
        pass
    