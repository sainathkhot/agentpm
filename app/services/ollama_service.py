import os
import requests
from dotenv import load_dotenv

load_dotenv()


class OllamaService:
    def __init__(self):
        self.base_url = os.getenv("OLLAMA_BASE_URL")
        self.model = os.getenv("OLLAMA_MODEL")

    def generate(self, prompt: str) -> str:
        url = f"{self.base_url}/api/generate"

        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0.2,
                "num_predict": 1200,
            },
        }

        response = requests.post(url, json=payload, timeout=550)
        response.raise_for_status()

        return response.json()["response"]