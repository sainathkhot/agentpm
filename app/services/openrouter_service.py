import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()


class OpenRouterService:
    def __init__(self):
        self.model = os.getenv("OPENROUTER_MODEL")

        self.client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=os.getenv("OPENROUTER_API_KEY"),
        )

    def generate(self, prompt: str) -> str:
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
            temperature=0.2,
        )

        content = response.choices[0].message.content

        if content is None:
            raise RuntimeError("Model returned an empty response.")

        return content.strip()