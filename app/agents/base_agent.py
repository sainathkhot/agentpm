from abc import ABC

from app.services.llm_service import LLMService


class BaseAgent(ABC):
    """
    Base class for all AI agents.

    Provides access to the shared LLM service.
    Future enhancements such as logging, retries,
    metrics, and structured output parsing will
    be added here.
    """

    def __init__(self):
        self.llm = LLMService()

    def generate(self, prompt: str) -> str:
        """
        Generate a response from the configured LLM.
        """
        return self.llm.generate(prompt)