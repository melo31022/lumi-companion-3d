from __future__ import annotations

import json
from typing import Any

ALLOWED_EMOTIONS = {"neutral", "happy", "sad", "angry", "surprised", "thinking"}

def build_system_prompt(language: str, memories: list[str]) -> str:
    if language == "auto":
        language_rule = "Responda no idioma usado pelo usuário."
    else:
        language_rule = f"Responda no idioma: {language}."
    memory_text = "\n".join(f"- {item}" for item in memories)
    return f"""Você é Lumi, uma companheira virtual energética.
{language_rule}
Lembranças:
{memory_text}
Retorne somente JSON com message e emotion."""
    
def parse_assistant_output(raw: str) -> dict[str, str]:
    try:
        data: Any = json.loads(raw.strip())
    except json.JSONDecodeError:
        data = None
    if isinstance(data, dict):
        message = data.get("message")
        emotion = data.get("emotion", "neutral")
        if isinstance(message, str) and message.strip():
            if emotion not in ALLOWED_EMOTIONS:
                emotion = "neutral"
            return {"message": message.strip(), "emotion": emotion}
    return {"message": raw.strip(), "emotion": "neutral"}
