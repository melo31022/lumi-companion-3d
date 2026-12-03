import pytest

from lumi.voice.providers import (
    ElevenLabsProvider,
    FishAudioProvider,
    PiperProvider,
    TTSProviderError,
    create_tts_provider,
)


def test_provider_factory_selects_piper_without_api_key():
    assert isinstance(create_tts_provider("piper"), PiperProvider)


def test_provider_factory_selects_fish_audio():
    assert isinstance(create_tts_provider("fish_audio"), FishAudioProvider)


def test_provider_factory_selects_elevenlabs():
    assert isinstance(create_tts_provider("elevenlabs"), ElevenLabsProvider)


def test_unknown_provider_is_rejected():
    with pytest.raises(TTSProviderError):
        create_tts_provider("unknown")


def test_missing_fish_key_is_reported():
    with pytest.raises(TTSProviderError, match="FISH_AUDIO_API_KEY"):
        FishAudioProvider().synthesize("Olá", {}, {})


def test_missing_elevenlabs_voice_is_reported():
    with pytest.raises(TTSProviderError, match="ELEVENLABS_API_KEY"):
        ElevenLabsProvider().synthesize("Hello", {}, {})
