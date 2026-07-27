import json
from app.services.ollama_service import OllamaService
# from app.services.openrouter_service import OpenRouterService

class LLMService:
    def __init__(self):
        self.provider = OllamaService()
        # self.provider = OpenRouterService()

    def generate(self, prompt: str) -> str:
        return self.provider.generate(prompt)
    
    def parse_json_response(
        self,
        response: str,
    ):
        """
        Clean and parse JSON returned by the LLM.
        """

        response = response.replace("```json", "")
        response = response.replace("```", "")
        response = response.strip()

        try:
            return json.loads(response)

        except json.JSONDecodeError as e:
            print("\n===== INVALID JSON RECEIVED =====\n")
            print(response)

            raise ValueError(
                f"LLM returned invalid JSON.\n\nOriginal Error:\n{e}"
            )