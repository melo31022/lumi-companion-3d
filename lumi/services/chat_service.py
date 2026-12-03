from __future__ import annotations

from lumi.ai.groq_client import GroqClient
from lumi.ai.personality import build_system_prompt, parse_assistant_output
from lumi.config import SettingsStore
from lumi.memory.store import MemoryStore


class ChatService:
    def __init__(self, settings_store: SettingsStore | None = None,
                 memory_store: MemoryStore | None = None) -> None:
        self.settings_store = settings_store or SettingsStore()
        self.memory_store = memory_store or MemoryStore()

    def respond(self, user_text: str) -> dict[str, str]:
        settings = self.settings_store.load()
        secrets = self.settings_store.load_secrets()
        client = GroqClient(
            api_key=secrets.get("GROQ_API_KEY", ""),
            model=settings["model"],
            temperature=settings["temperature"],
            max_tokens=settings["max_tokens"],
        )
        messages = [{
            "role": "system",
            "content": build_system_prompt(
                settings.get("language", "auto"),
                self.memory_store.memories(),
                settings.get("custom_context", ""),
            ),
        }]
        messages.extend(self.memory_store.recent_messages(limit=16))
        messages.append({"role": "user", "content": user_text})

        raw = client.complete(messages)
        result = parse_assistant_output(raw)
        self.memory_store.add_message("user", user_text)
        self.memory_store.add_message("assistant", result["message"])
        return result
