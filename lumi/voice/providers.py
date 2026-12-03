from __future__ import annotations

import uuid
from pathlib import Path

import httpx

from lumi.config import get_data_dir


class TTSProviderError(RuntimeError):
    pass


class TTSProvider:
    """Provider interface. Implementations return a generated audio file path."""

    def synthesize(self, text: str, settings: dict, secrets: dict[str, str]) -> Path:
        raise NotImplementedError


def _audio_target() -> Path:
    target_dir = get_data_dir() / "audio-cache"
    target_dir.mkdir(parents=True, exist_ok=True)

    # Keep only a small rolling cache; old responses are temporary files.
    def modified_at(path: Path) -> float:
        try:
            return path.stat().st_mtime
        except OSError:
            return 0.0

    old_files = sorted(
        target_dir.glob("lumi-*.mp3"),
        key=modified_at,
        reverse=True,
    )
    for old_file in old_files[4:]:
        try:
            old_file.unlink(missing_ok=True)
        except OSError:
            pass

    return target_dir / f"lumi-{uuid.uuid4().hex}.mp3"


class FishAudioProvider(TTSProvider):
    endpoint = "https://api.fish.audio/v1/tts"

    def synthesize(self, text: str, settings: dict, secrets: dict[str, str]) -> Path:
        api_key = secrets.get("FISH_AUDIO_API_KEY", "").strip()
        if not api_key:
            raise TTSProviderError("Adicione a FISH_AUDIO_API_KEY nas configurações.")
        payload = {"text": text, "format": "mp3"}
        voice_id = settings.get("fish_voice_id", "").strip()
        if voice_id:
            payload["reference_id"] = voice_id
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "model": settings.get("fish_model", "s2.1-pro"),
        }
        with httpx.Client(timeout=120.0) as client:
            response = client.post(self.endpoint, headers=headers, json=payload)
            response.raise_for_status()
        if not response.content:
            raise TTSProviderError("O Fish Audio retornou áudio vazio.")
        target = _audio_target()
        target.write_bytes(response.content)
        return target


class ElevenLabsProvider(TTSProvider):
    base_url = "https://api.elevenlabs.io/v1/text-to-speech"

    def synthesize(self, text: str, settings: dict, secrets: dict[str, str]) -> Path:
        api_key = secrets.get("ELEVENLABS_API_KEY", "").strip()
        voice_id = settings.get("elevenlabs_voice_id", "").strip()
        if not api_key:
            raise TTSProviderError("Adicione a ELEVENLABS_API_KEY nas configurações.")
        if not voice_id:
            raise TTSProviderError("Informe o Voice ID da ElevenLabs nas configurações.")

        style = settings.get("voice_style", "energetic")
        voice_profiles = {
            "energetic": {"stability": 0.35, "style": 0.75},
            "natural": {"stability": 0.52, "style": 0.45},
            "soft": {"stability": 0.72, "style": 0.25},
        }
        profile = voice_profiles.get(style, voice_profiles["energetic"])
        url = f"{self.base_url}/{voice_id}"
        headers = {
            "xi-api-key": api_key,
            "Content-Type": "application/json",
            "Accept": "audio/mpeg",
        }
        payload = {
            "text": text,
            "model_id": settings.get("elevenlabs_model", "eleven_multilingual_v2"),
            "voice_settings": {
                "stability": profile["stability"],
                "similarity_boost": 0.78,
                "style": profile["style"],
                "use_speaker_boost": True,
            },
        }
        with httpx.Client(timeout=120.0) as client:
            response = client.post(url, headers=headers, json=payload)
            response.raise_for_status()
        if not response.content:
            raise TTSProviderError("A ElevenLabs retornou áudio vazio.")
        target = _audio_target()
        target.write_bytes(response.content)
        return target


def create_tts_provider(name: str) -> TTSProvider:
    providers: dict[str, type[TTSProvider]] = {
        "fish_audio": FishAudioProvider,
        "elevenlabs": ElevenLabsProvider,
    }
    provider_class = providers.get(name)
    if provider_class is None:
        raise TTSProviderError(f"Provedor TTS desconhecido: {name}")
    return provider_class()


class VoiceManager:
    def __init__(self, settings_store=None) -> None:
        from lumi.config import SettingsStore
        self.settings_store = settings_store or SettingsStore()

    def synthesize(self, text: str) -> Path:
        settings = self.settings_store.load()
        secrets = self.settings_store.load_secrets()
        provider = create_tts_provider(settings.get("tts_provider", "fish_audio"))
        return provider.synthesize(text, settings, secrets)
