from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from dotenv import dotenv_values


DEFAULT_SETTINGS: dict[str, Any] = {
    "model": "openai/gpt-oss-120b",
    "temperature": 0.8,
    "max_tokens": 700,
    "voice_enabled": True,
    "audio_output_device": "",
    "voice_style": "natural",
    "tts_provider": "piper",
    "piper_voice_id": "pt_BR-faber-medium",
    "cartesia_voice_id": "",
    "cartesia_model": "sonic-3.6",
    "performance_profile": "balanced",
    "ui_animations": True,
    "autonomy_enabled": True,
    "autonomy_interval_seconds": 45,
    "behavior_intensity": 0.8,
    "custom_context": "",
    "display_mode": "windowed",
    "window_resolution": "1280x820",
    "character_model_path": "",
    "language": "auto",
    "fish_model": "s2.1-pro",
    "fish_voice_id": "",
    "elevenlabs_model": "eleven_multilingual_v2",
    "elevenlabs_voice_id": "",
}


def get_data_dir() -> Path:
    """Return a per-user writable directory for settings, secrets and memory."""
    if os.name == "nt":
        base = Path(os.environ.get("APPDATA", Path.home() / "AppData" / "Roaming"))
    else:
        base = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config"))
    path = base / "Lumi"
    path.mkdir(parents=True, exist_ok=True)
    return path


class SettingsStore:
    """Stores non-secret preferences as JSON and API keys in a local .env file."""

    def __init__(self, root_dir: Path | None = None) -> None:
        self.root_dir = Path(root_dir) if root_dir else get_data_dir()
        self.root_dir.mkdir(parents=True, exist_ok=True)
        self.settings_path = self.root_dir / "settings.json"
        self.secrets_path = self.root_dir / ".env"

    def load(self) -> dict[str, Any]:
        settings = DEFAULT_SETTINGS.copy()
        try:
            if self.settings_path.exists():
                loaded = json.loads(self.settings_path.read_text(encoding="utf-8"))
                if isinstance(loaded, dict):
                    settings.update(loaded)
        except (OSError, json.JSONDecodeError):
            pass
        return settings

    def save(self, settings: dict[str, Any]) -> None:
        safe = {key: value for key, value in settings.items() if key in DEFAULT_SETTINGS}
        self.settings_path.write_text(
            json.dumps(safe, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    def load_secrets(self) -> dict[str, str]:
        values = dotenv_values(self.secrets_path)
        return {key: str(value) for key, value in values.items() if value}

    def save_secrets(self, secrets: dict[str, str]) -> None:
        current = self.load_secrets()
        for key in ("GROQ_API_KEY", "FISH_AUDIO_API_KEY", "ELEVENLABS_API_KEY", "CARTESIA_API_KEY"):
            if key in secrets:
                value = secrets[key].strip()
                if value:
                    current[key] = value
                else:
                    current.pop(key, None)

        lines = [f"{key}={json.dumps(value, ensure_ascii=False)}" for key, value in current.items()]
        self.secrets_path.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")
        try:
            self.secrets_path.chmod(0o600)
        except OSError:
            pass
