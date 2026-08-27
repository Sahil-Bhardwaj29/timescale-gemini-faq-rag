from typing import Any, Dict, List, Type

from google import genai
from google.genai import types
from pydantic import BaseModel

from config.settings import get_settings


class LLMFactory:
    def __init__(self, provider: str):
        self.provider = provider
        self.settings = getattr(get_settings(), provider)
        self.client = self._initialize_client()

    def _initialize_client(self) -> Any:
        if self.provider == "gemini":
            return genai.Client(api_key=self.settings.api_key)
        raise ValueError(f"Unsupported LLM provider: {self.provider}")

    def create_completion(
        self, response_model: Type[BaseModel], messages: List[Dict[str, str]], **kwargs
    ) -> Any:
        system_instruction = next(
            (message["content"] for message in messages if message["role"] == "system"),
            None,
        )
        contents = [
            types.Content(
                role="model" if message["role"] == "assistant" else "user",
                parts=[types.Part.from_text(text=message["content"])],
            )
            for message in messages
            if message["role"] != "system"
        ]
        config_kwargs = {
            "temperature": kwargs.get("temperature", self.settings.temperature),
            "response_mime_type": "application/json",
            "response_schema": response_model,
        }
        max_tokens = kwargs.get("max_tokens", self.settings.max_tokens)
        if max_tokens is not None:
            config_kwargs["max_output_tokens"] = max_tokens
        if system_instruction:
            config_kwargs["system_instruction"] = system_instruction

        response = self.client.models.generate_content(
            model=kwargs.get("model", self.settings.default_model),
            contents=contents,
            config=types.GenerateContentConfig(**config_kwargs),
        )
        return response.parsed
