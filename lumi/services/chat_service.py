from __future__ import annotations

from typing import Any

from lumi.ai.groq_client import GroqClient
from lumi.ai.personality import (
    build_system_prompt,
    parse_assistant_output,
    parse_behavior_output,
)
from lumi.config import SettingsStore
from lumi.memory.store import MemoryStore


class ChatService:
    def __init__(
        self,
        settings_store: SettingsStore | None = None,
        memory_store: MemoryStore | None = None,
    ) -> None:
        self.settings_store = settings_store or SettingsStore()
        self.memory_store = memory_store or MemoryStore()

    def _client(
        self,
        settings: dict[str, Any],
        secrets: dict[str, str],
        max_tokens: int | None = None,
    ) -> GroqClient:
        return GroqClient(
            api_key=secrets.get("GROQ_API_KEY", ""),
            model=settings["model"],
            temperature=settings["temperature"],
            max_tokens=max_tokens if max_tokens is not None else settings["max_tokens"],
        )

    @staticmethod
    def _behavior_scale(settings: dict[str, Any]) -> float:
        try:
            return max(0.0, min(1.0, float(settings.get("behavior_intensity", 0.8))))
        except (TypeError, ValueError):
            return 0.8

    def respond(self, user_text: str) -> dict[str, Any]:
        settings = self.settings_store.load()
        secrets = self.settings_store.load_secrets()
        client = self._client(settings, secrets)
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
        result = parse_assistant_output(
            raw,
            intensity_scale=self._behavior_scale(settings),
        )
        self.memory_store.add_message("user", user_text)
        self.memory_store.add_message("assistant", result["message"])
        return result

    def decide_idle_behavior(
        self,
        previous_behavior: dict[str, Any] | None = None,
    ) -> dict[str, Any] | None:
        """Ask Groq for one brief, non-verbal action after a sustained idle period."""
        settings = self.settings_store.load()
        if not bool(settings.get("autonomy_enabled", True)):
            return None

        secrets = self.settings_store.load_secrets()
        client = self._client(settings, secrets, max_tokens=160)
        messages = [{
            "role": "system",
            "content": build_system_prompt(
                settings.get("language", "auto"),
                self.memory_store.memories(limit=12),
                settings.get("custom_context", ""),
                behavior_only=True,
            ),
        }]
        messages.extend(self.memory_store.recent_messages(limit=8))
        previous = ""
        if isinstance(previous_behavior, dict):
            previous = (
                f"Último comando corporal: gesto={previous_behavior.get('gesture', 'none')}, "
                f"cabeça={previous_behavior.get('head', 'neutral')}, "
                f"olhar={previous_behavior.get('gaze', 'user')}."
            )
        messages.append({
            "role": "user",
            "content": (
                "A conversa está em pausa e você está aguardando. Escolha uma ação corporal "
                "curta e discreta que combine com seu estado e o contexto recente. Não escreva "
                "uma fala, não inicie uma nova conversa e não repita a última ação. Se nenhum "
                "movimento fizer sentido, escolha gesture=none e intensidade=0. "
                + previous
            ),
        })
        raw = client.complete(messages)
        return parse_behavior_output(
            raw,
            intensity_scale=self._behavior_scale(settings),
        )
