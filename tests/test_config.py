from lumi.config import DEFAULT_SETTINGS, SettingsStore


def test_default_settings_include_groq_and_voice_options(tmp_path):
    settings = SettingsStore(tmp_path).load()
    assert settings["model"] == DEFAULT_SETTINGS["model"]
    assert settings["voice_enabled"] is True
    assert settings["audio_output_device"] == ""
    assert settings["voice_style"] == "natural"
    assert settings["tts_provider"] == "piper"
    assert settings["piper_voice_id"] == "pt_BR-faber-medium"
    assert settings["cartesia_model"] == "sonic-3.6"
    assert settings["performance_profile"] == "balanced"
    assert settings["ui_animations"] is True
    assert settings["custom_context"] == ""
    assert settings["character_model_path"] == ""


def test_save_and_load_settings_filters_unknown_keys(tmp_path):
    store = SettingsStore(tmp_path)
    store.save({"model": "test-model", "language": "pt-BR", "custom_context": "Friendly tone", "character_model_path": "avatar.glb", "unknown": "ignored"})
    loaded = store.load()
    assert loaded["model"] == "test-model"
    assert loaded["language"] == "pt-BR"
    assert loaded["custom_context"] == "Friendly tone"
    assert loaded["character_model_path"] == "avatar.glb"
    assert "unknown" not in loaded


def test_secrets_are_saved_outside_settings_json(tmp_path):
    store = SettingsStore(tmp_path)
    store.save_secrets({"GROQ_API_KEY": "test-key"})
    assert store.load_secrets()["GROQ_API_KEY"] == "test-key"
    assert store.secrets_path.exists()
    assert not store.settings_path.exists()


def test_audio_output_device_is_saved_and_restored(tmp_path):
    store = SettingsStore(tmp_path)
    store.save({"audio_output_device": "audio-device-123"})
    assert store.load()["audio_output_device"] == "audio-device-123"


def test_cartesia_key_is_saved_locally(tmp_path):
    store = SettingsStore(tmp_path)
    store.save_secrets({"CARTESIA_API_KEY": "cartesia-test-key"})
    assert store.load_secrets()["CARTESIA_API_KEY"] == "cartesia-test-key"


def test_blank_secret_removes_existing_key(tmp_path):
    store = SettingsStore(tmp_path)
    store.save_secrets({"GROQ_API_KEY": "test-key"})
    store.save_secrets({"GROQ_API_KEY": ""})
    assert "GROQ_API_KEY" not in store.load_secrets()
