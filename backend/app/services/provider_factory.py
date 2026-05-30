import os

from app.services.llm_provider import BaseLLMProvider
from app.services.mock_llm_provider import MockLLMProvider
from app.services.openai_provider import OpenAIProvider


def get_llm_provider() -> BaseLLMProvider:
    if os.getenv("AI_PROVIDER", "mock").lower() == "openai" and os.getenv("OPENAI_API_KEY"):
        return OpenAIProvider()
    return MockLLMProvider()

