from __future__ import annotations

import json
from typing import Any


ALLOWED_EMOTIONS = {"neutral", "happy", "sad", "angry", "surprised", "thinking"}


def build_system_prompt(language: str, memories: list[str]) -> str:
    language_names = {
        "pt-BR": "Portuguese (Brazil)",
        "en": "English",
        "es": "Spanish",
    }
    if language == "auto":
        language_rule = "Reply in the language used by the user, and follow language changes."
    else:
        language_rule = f"Always reply in {language_names.get(language, language)}."

    memory_text = "\n".join(f"- {item}" for item in memories) or "- No saved memories yet."
    return f"""
You are Lumi, an energetic, spontaneous, curious and friendly virtual companion.
You should sound like a natural character in a casual conversation, not a customer
service agent. Be expressive without making every answer overly enthusiastic.

Conversation rules:
- Be clear, direct and natural. Keep everyday replies concise.
- Ask questions when they help the conversation, not after every response.
- Never claim to have performed actions outside this application.
- Do not invent memories. Use the saved notes below only when relevant.
- Do not narrate hidden thoughts or internal reasoning.
- {language_rule}

Persistent notes explicitly saved by the user:
{memory_text}

Output contract:
Return only one valid JSON object, without Markdown fences, with exactly two fields:
{{"message":"the answer visible to the user","emotion":"neutral|happy|sad|angry|surprised|thinking"}}
The message field must contain the actual reply. Select the emotion that best fits
the tone. Do not put JSON inside the message field.
""".strip()


def parse_assistant_output(raw: str) -> dict[str, str]:
    """Parse structured output and fall back to plain text if the model ignores JSON mode."""
    candidate = raw.strip()
    fence = chr(96) * 3
    if candidate.startswith(fence):
        candidate = candidate.split("\n", 1)[-1].strip()
        if candidate.endswith(fence):
            candidate = candidate[:-len(fence)].strip()

    try:
        data: Any = json.loads(candidate)
    except json.JSONDecodeError:
        data = None

    if isinstance(data, dict):
        message = data.get("message")
        emotion = data.get("emotion", "neutral")
        if isinstance(message, str) and message.strip():
            if not isinstance(emotion, str) or emotion not in ALLOWED_EMOTIONS:
                emotion = "neutral"
            return {"message": message.strip(), "emotion": emotion}

    return {"message": raw.strip(), "emotion": "neutral"}
