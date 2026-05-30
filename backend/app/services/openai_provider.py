import json
import os

from app.schemas import DesignChangeRequest, DesignPlan, RetrievedContext
from app.services.llm_provider import BaseLLMProvider
from app.services.mock_llm_provider import MockLLMProvider


class OpenAIProvider(BaseLLMProvider):
    provider_name = "openai"

    def __init__(self) -> None:
        from openai import OpenAI

        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.fallback = MockLLMProvider()

    def generate_design_plan(
        self,
        request: DesignChangeRequest,
        context: list[RetrievedContext],
    ) -> DesignPlan:
        prompt = {
            "instruction": (
                "Generate a valid JSON design implementation plan. Use only the retrieved context. "
                "Include impacted components, content updates, token updates, implementation tasks, "
                "acceptance checks, risks, and rollout plan."
            ),
            "request": request.model_dump(),
            "retrieved_context": [item.model_dump() for item in context],
        }
        try:
            response = self.client.chat.completions.create(
                model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
                messages=[
                    {"role": "system", "content": "Return valid JSON only. Do not include markdown."},
                    {"role": "user", "content": json.dumps(prompt)},
                ],
                response_format={"type": "json_object"},
                temperature=0.2,
            )
            content = response.choices[0].message.content or "{}"
            return DesignPlan.model_validate(json.loads(content))
        except Exception:
            return self.fallback.generate_design_plan(request, context)

