import json

from lumi.config import DEFAULT_SETTINGS, SettingsStore


def test_default_settings_include_groq_model(tmp_path):
    store = SettingsStore(tmp_path)
    settings = store.load()
    assert settings["model"] == DEFAULT_SETTINGS["model"]
    assert settings["voice_enabled"] is True


def test_save_and_load_settings(tmp_path):
    store = SettingsStore(tmp_path)
    store.save({"model": "test-model", "language": "pt-BR", "unknown": "ignored"})
    loaded = store.load()
    assert loaded["model"] == "test-model"
    assert loaded["language"] == "pt-BR"
    assert "unknown" not in loaded


def test_secrets_are_saved_outside_repository_and_round_trip(tmp_path):
    store = SettingsStore(tmp_path)
    store.save_secrets({"GROQ_API_KEY": "test-key"})
    assert store.load_secrets()["GROQ_API_KEY"] == "test-key"
    assert json.loads(store.settings_path.read_text(encoding="utf-8")) == {}
