"""OpenAI GPT-5 captioning adapter."""
from __future__ import annotations

from pathlib import Path

from openai import OpenAI

from fish_ai.application.ports import CaptioningPort
from fish_ai.config import get_settings


class OpenAICaptioner(CaptioningPort):
    """Generates fish descriptions using GPT-5."""

    def __init__(self, model: str = "gpt-5.0-mini") -> None:
        settings = get_settings()
        if not settings.openai_api_key:
            raise ValueError("OpenAI API key not configured")
        self._client = OpenAI(api_key=settings.openai_api_key)
        self._model = model

    def caption(self, image_path: str, prompt: str | None = None) -> dict:
        image_file = Path(image_path)
        if not image_file.exists():
            raise FileNotFoundError(str(image_file))
        message = prompt or "Describe this fish with name, rarity, and lore."
        with image_file.open("rb") as image_handle:
            response = self._client.responses.create(
                model=self._model,
                input=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": message},
                            {
                                "type": "input_image",
                                "image": {
                                    "name": image_file.name,
                                    "data": image_handle.read(),
                                },
                            },
                        ],
                    }
                ],
                max_output_tokens=400,
                temperature=0.9,
            )
        content = response.output_text
        return {"caption": content, "model": self._model}
