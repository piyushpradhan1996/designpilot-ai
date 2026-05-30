from abc import ABC, abstractmethod

from app.schemas import DesignChangeRequest, DesignPlan, RetrievedContext


class BaseLLMProvider(ABC):
    provider_name: str

    @abstractmethod
    def generate_design_plan(
        self,
        request: DesignChangeRequest,
        context: list[RetrievedContext],
    ) -> DesignPlan:
        raise NotImplementedError

