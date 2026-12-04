import pytest

from lumi.voice.providers import (
    CartesiaProvider,
    ElevenLabsProvider,
    FishAudioProvider,
    PiperProvider,
    TTSProviderError,
    create_tts_provider,
)


def test_provider_factory_selects_piper_without_api_key():
    assert isinstance(create_tts_provider("piper"), PiperProvider)


def test_provider_factory_selects_cartesia():
    assert isinstance(create_tts_provider("cartesia"), CartesiaProvider)


def test_missing_cartesia_key_is_reported():
    with pytest.raises(TTSProviderError, match="CARTESIA_API_KEY"):
        CartesiaProvider().synthesize("Olá", {}, {})


def test_missing_cartesia_voice_is_reported():
    with pytest.raises(TTSProviderError, match="Voice ID"):
        CartesiaProvider().synthesize("Olá", {}, {"CARTESIA_API_KEY": "test-key"})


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


def test_cartesia_sends_voice_id_as_string_and_streams_audio(monkeypatch, tmp_path):
    from lumi.voice import providers

    captured = {}

    class FakeResponse:
        is_error = False

        def __enter__(self):
            return self

        def __exit__(self, *_args):
            return False

        def iter_bytes(self, _chunk_size):
            yield b"a" * 256

    class FakeClient:
        def __init__(self, **_kwargs):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *_args):
            return False

        def stream(self, method, url, headers, json):
            captured.update(method=method, url=url, headers=headers, payload=json)
            return FakeResponse()

    target = tmp_path / "voice.mp3"
    monkeypatch.setattr(providers.httpx, "Client", FakeClient)
    monkeypatch.setattr(providers, "_audio_target", lambda _extension: target)

    result = CartesiaProvider().synthesize(
        "Olá",
        {"cartesia_voice_id": "selected-voice", "language": "pt-BR"},
        {"CARTESIA_API_KEY": "test-key"},
    )

    assert result == target
    assert captured["payload"]["voice"] == "selected-voice"
    assert captured["payload"]["language"] == "pt-BR"
    assert target.stat().st_size == 256


def test_cartesia_voice_catalog_filters_and_paginates(monkeypatch):
    from lumi.voice import providers

    calls = []

    class FakeResponse:
        def __init__(self, payload):
            self.payload = payload

        def raise_for_status(self):
            return None

        def json(self):
            return self.payload

    class FakeClient:
        def __init__(self, **_kwargs):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *_args):
            return False

        def get(self, _url, headers, params):
            calls.append(dict(params))
            if len(calls) == 1:
                return FakeResponse({
                    "data": [{"id": "voice-a"}],
                    "has_more": True,
                    "next_page": "voice-a",
                })
            return FakeResponse({
                "data": [{"id": "voice-b"}],
                "has_more": False,
                "next_page": None,
            })

    monkeypatch.setattr(providers.httpx, "Client", FakeClient)
    voices = CartesiaProvider.list_voices("test-key", "pt-BR", "feminine")

    assert [voice["id"] for voice in voices] == ["voice-a", "voice-b"]
    assert calls[0]["gender"] == "feminine"
    assert calls[0]["language"] == "pt-BR"
    assert calls[0]["expand[]"] == "preview_file_url"
    assert calls[1]["starting_after"] == "voice-a"
