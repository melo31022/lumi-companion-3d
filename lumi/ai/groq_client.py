from __future__ import annotations

import httpx


class GroqClient:
    """Minimal OpenAI-compatible client for Groq Chat Completions."""

    endpoint = "https://api.groq.com/openai/v1/chat/completions"

    def __init__(self, api_key: str, model: str, temperature: float = 0.8,
                 max_tokens: int = 700, timeout: float = 60.0) -> None:
        if not api_key.strip():
            raise ValueError("Configure sua GROQ_API_KEY nas configurações.")
        self.api_key = api_key.strip()
        self.model = model.strip()
        self.temperature = float(temperature)
        self.max_tokens = int(max_tokens)
        self.timeout = timeout

    def complete(self, messages: list[dict[str, str]]) -> str:
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
            "response_format": {"type": "json_object"},
        }
        with httpx.Client(timeout=self.timeout) as client:
            response = client.post(self.endpoint, headers=headers, json=payload)
            if response.status_code in (400, 422):
                body = response.text.lower()
                if "response_format" in body or "json_object" in body:
                    payload.pop("response_format", None)
                    response = client.post(self.endpoint, headers=headers, json=payload)
            response.raise_for_status()
            data = response.json()

        try:
            content = data["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as exc:
            raise RuntimeError("A Groq retornou uma resposta em formato inesperado.") from exc
        if not isinstance(content, str) or not content.strip():
            raise RuntimeError("A Groq retornou uma resposta vazia.")
        return content.strip()
