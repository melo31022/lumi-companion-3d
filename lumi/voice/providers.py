from __future__ import annotations

import shutil
import uuid
import wave
from pathlib import Path
from urllib.parse import urlparse
from urllib.request import urlopen

import httpx

from lumi.config import get_data_dir


class TTSProviderError(RuntimeError):
    pass


class TTSProvider:
    """Provider interface. Implementations return a generated audio file path."""

    def synthesize(self, text: str, settings: dict, secrets: dict[str, str]) -> Path:
        raise NotImplementedError


def _audio_target(extension: str = ".mp3") -> Path:
    target_dir = get_data_dir() / "audio-cache"
    target_dir.mkdir(parents=True, exist_ok=True)

    def modified_at(path: Path) -> float:
        try:
            return path.stat().st_mtime
        except OSError:
            return 0.0

    old_files = sorted(target_dir.glob("lumi-*"), key=modified_at, reverse=True)
    for old_file in old_files[4:]:
        try:
            old_file.unlink(missing_ok=True)
        except OSError:
            pass

    return target_dir / f"lumi-{uuid.uuid4().hex}{extension}"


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
        target = _audio_target(".mp3")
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
        target = _audio_target(".mp3")
        target.write_bytes(response.content)
        return target


class CartesiaProvider(TTSProvider):
    """Low-latency Cartesia Sonic provider using streamed HTTP response writes."""

    endpoint = "https://api.cartesia.ai/tts/bytes"
    api_version = "2026-08-14"

    @classmethod
    def list_voices(
        cls, api_key: str, language: str = "pt-BR", gender: str | None = None
    ) -> list[dict]:
        """Return Cartesia voices filtered by locale and optional gender."""
        if not api_key.strip():
            raise TTSProviderError("Adicione a CARTESIA_API_KEY nas configurações.")
        params = {"limit": 100, "language": language, "expand[]": "preview_file_url"}
        if gender in {"feminine", "masculine", "gender_neutral"}:
            params["gender"] = gender
        headers = {
            "Authorization": f"Bearer {api_key.strip()}",
            "Cartesia-Version": cls.api_version,
        }
        try:
            voices: list[dict] = []
            page_count = 0
            with httpx.Client(timeout=httpx.Timeout(25.0, connect=8.0)) as client:
                while True:
                    response = client.get(
                        "https://api.cartesia.ai/voices", headers=headers, params=params
                    )
                    response.raise_for_status()
                    payload = response.json()
                    if not isinstance(payload, dict):
                        break
                    page = payload.get("data", [])
                    if isinstance(page, list):
                        voices.extend(
                            voice for voice in page
                            if isinstance(voice, dict) and voice.get("id")
                        )
                    page_count += 1
                    next_page = payload.get("next_page")
                    if not payload.get("has_more") or not next_page or page_count >= 10:
                        break
                    params["starting_after"] = next_page
        except (httpx.HTTPError, ValueError) as exc:
            raise TTSProviderError(f"Não consegui carregar o catálogo Cartesia: {exc}") from exc
        return voices

    @classmethod
    def download_preview(cls, api_key: str, preview_url: str) -> Path:
        """Download a voice preview supplied by Cartesia's authenticated catalog."""
        parsed = urlparse(preview_url)
        if parsed.scheme != "https" or not parsed.netloc:
            raise TTSProviderError("O endereço de prévia retornado pela Cartesia é inválido.")
        target = _audio_target(".mp3")
        headers = {
            "Authorization": f"Bearer {api_key.strip()}",
            "Cartesia-Version": cls.api_version,
        }
        written = 0
        try:
            with httpx.Client(timeout=httpx.Timeout(30.0, connect=8.0)) as client:
                with client.stream("GET", preview_url, headers=headers) as response:
                    response.raise_for_status()
                    with target.open("wb") as output:
                        for chunk in response.iter_bytes(16 * 1024):
                            if chunk:
                                output.write(chunk)
                                written += len(chunk)
        except (httpx.HTTPError, OSError) as exc:
            target.unlink(missing_ok=True)
            raise TTSProviderError(f"Não consegui baixar a prévia da voz: {exc}") from exc
        if written <= 128:
            target.unlink(missing_ok=True)
            raise TTSProviderError("A Cartesia não retornou uma prévia de áudio válida.")
        return target

    def synthesize(self, text: str, settings: dict, secrets: dict[str, str]) -> Path:
        api_key = secrets.get("CARTESIA_API_KEY", "").strip()
        voice_id = str(settings.get("cartesia_voice_id", "")).strip()
        if not api_key:
            raise TTSProviderError("Adicione a CARTESIA_API_KEY nas configurações.")
        if not voice_id:
            raise TTSProviderError(
                "Informe o Voice ID da Cartesia. Ele identifica a voz feminina ou masculina escolhida."
            )
        language = str(settings.get("language", "auto")).lower()
        if language == "auto" or language.startswith("pt"):
            language = "pt-BR"
        elif language.startswith("en"):
            language = "en"
        elif language.startswith("es"):
            language = "es"
        else:
            language = "pt-BR"

        payload = {
            "model_id": str(settings.get("cartesia_model", "sonic-3.6")).strip() or "sonic-3.6",
            "transcript": text[:5000],
            "voice": voice_id,
            "language": language,
            "output_format": {
                "container": "mp3",
                "sample_rate": 44100,
            },
        }
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Cartesia-Version": self.api_version,
            "Content-Type": "application/json",
            "Accept": "audio/mpeg",
        }
        target = _audio_target(".mp3")
        written = 0
        try:
            timeout = httpx.Timeout(connect=12.0, read=120.0, write=30.0, pool=12.0)
            with httpx.Client(timeout=timeout) as client:
                with client.stream("POST", self.endpoint, headers=headers, json=payload) as response:
                    if response.is_error:
                        detail = response.read().decode("utf-8", errors="replace")[:500]
                        raise TTSProviderError(
                            f"Cartesia ({response.status_code}): {detail or 'falha na síntese de voz.'}"
                        )
                    with target.open("wb") as output:
                        for chunk in response.iter_bytes(32 * 1024):
                            if chunk:
                                output.write(chunk)
                                written += len(chunk)
        except TTSProviderError:
            target.unlink(missing_ok=True)
            raise
        except (httpx.HTTPError, OSError) as exc:
            target.unlink(missing_ok=True)
            raise TTSProviderError(f"Não consegui gerar a voz pela Cartesia: {exc}") from exc

        if written <= 128:
            target.unlink(missing_ok=True)
            raise TTSProviderError("A Cartesia retornou um áudio vazio ou incompleto.")
        return target


class PiperProvider(TTSProvider):
    """Free, offline Brazilian Portuguese TTS. No API key or request quota."""

    MODEL_BASE = "https://huggingface.co/rhasspy/piper-voices/resolve/main"
    VOICES = {
        "pt_BR-faber-medium": "pt/pt_BR/faber/medium/pt_BR-faber-medium",
        "pt_BR-cadu-medium": "pt/pt_BR/cadu/medium/pt_BR-cadu-medium",
        "pt_BR-jeff-medium": "pt/pt_BR/jeff/medium/pt_BR-jeff-medium",
    }
    _loaded_voices = {}

    def _model_files(self, voice_id: str) -> tuple[Path, Path]:
        relative = self.VOICES.get(voice_id)
        if not relative:
            raise TTSProviderError("Voz Piper desconhecida. Escolha uma voz pt-BR disponível.")
        voice_dir = get_data_dir() / "voices" / "piper"
        voice_dir.mkdir(parents=True, exist_ok=True)
        model_path = voice_dir / f"{voice_id}.onnx"
        config_path = voice_dir / f"{voice_id}.onnx.json"

        for target, suffix in ((model_path, ".onnx"), (config_path, ".onnx.json")):
            if target.is_file() and target.stat().st_size > 1024:
                continue
            url = f"{self.MODEL_BASE}/{relative}{suffix}"
            temporary = target.with_suffix(target.suffix + ".part")
            try:
                with urlopen(url, timeout=90) as response, temporary.open("wb") as output:
                    shutil.copyfileobj(response, output)
                if temporary.stat().st_size <= 1024:
                    raise TTSProviderError("O arquivo de voz baixado está incompleto.")
                temporary.replace(target)
            except Exception as exc:
                temporary.unlink(missing_ok=True)
                if isinstance(exc, TTSProviderError):
                    raise
                raise TTSProviderError(
                    "Não consegui baixar a voz Piper. Verifique sua conexão e tente novamente."
                ) from exc
        return model_path, config_path

    def synthesize(self, text: str, settings: dict, secrets: dict[str, str]) -> Path:
        try:
            from piper import PiperVoice
        except ImportError as exc:
            raise TTSProviderError(
                "O motor Piper não está instalado. Reinstale a Lumi ou execute: pip install piper-tts"
            ) from exc

        voice_id = settings.get("piper_voice_id", "pt_BR-faber-medium")
        model_path, _ = self._model_files(voice_id)
        voice = self._loaded_voices.get(str(model_path))
        if voice is None:
            try:
                voice = PiperVoice.load(str(model_path))
            except Exception as exc:
                raise TTSProviderError(f"Não consegui carregar a voz Piper: {exc}") from exc
            self._loaded_voices[str(model_path)] = voice

        target = _audio_target(".wav")
        try:
            with wave.open(str(target), "wb") as wav_file:
                voice.synthesize_wav(text, wav_file)
        except Exception:
            target.unlink(missing_ok=True)
            raise
        if target.stat().st_size <= 44:
            target.unlink(missing_ok=True)
            raise TTSProviderError("O Piper não gerou áudio para esta resposta.")
        return target


def create_tts_provider(name: str) -> TTSProvider:
    providers: dict[str, type[TTSProvider]] = {
        "piper": PiperProvider,
        "cartesia": CartesiaProvider,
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
        provider = create_tts_provider(settings.get("tts_provider", "piper"))
        return provider.synthesize(text, settings, secrets)
