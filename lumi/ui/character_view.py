from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QUrl
from PySide6.QtWebEngineCore import QWebEngineSettings
from PySide6.QtWebEngineWidgets import QWebEngineView

from lumi.character.controller import CharacterController
from lumi.config import SettingsStore, get_data_dir


class CharacterView(QWebEngineView):
    """Embedded Three.js viewport with built-in and user-imported 3D characters."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        settings = self.settings()
        settings.setAttribute(
            QWebEngineSettings.WebAttribute.LocalContentCanAccessFileUrls, True
        )
        settings.setAttribute(
            QWebEngineSettings.WebAttribute.LocalContentCanAccessRemoteUrls, True
        )
        settings.setAttribute(QWebEngineSettings.WebAttribute.WebGLEnabled, True)

        self.setStyleSheet("border: 0; background: #172123;")
        self.controller = CharacterController(self)
        self._page_loaded = False
        self._pending_model: Path | None = None
        self._performance_profile = SettingsStore().load().get("performance_profile", "balanced")
        self.loadFinished.connect(self._on_page_loaded)

        page = Path(__file__).resolve().parent / "web" / "index.html"
        self.load(QUrl.fromLocalFile(str(page)))

    def _on_page_loaded(self, success: bool) -> None:
        self._page_loaded = bool(success)
        if success:
            self.controller.set_performance_profile(self._performance_profile)
            self.load_custom_character()

    def set_performance_profile(self, profile: str) -> None:
        self._performance_profile = profile
        if self._page_loaded:
            self.controller.set_performance_profile(profile)

    def set_emotion(self, emotion: str) -> None:
        if self._page_loaded:
            self.controller.set_emotion(emotion)

    def set_talking(self, talking: bool) -> None:
        if self._page_loaded:
            self.controller.set_talking(talking)

    def set_behavior_state(self, state: str) -> None:
        if self._page_loaded:
            self.controller.set_behavior_state(state)

    def apply_behavior(self, behavior) -> None:
        if self._page_loaded:
            self.controller.apply_behavior(behavior)

    def clear_behavior(self) -> None:
        if self._page_loaded:
            self.controller.clear_behavior()

    def set_lip_sync_text(self, text: str) -> None:
        if self._page_loaded:
            self.controller.set_lip_sync_text(text)

    def set_lip_sync_progress(self, progress: float) -> None:
        if self._page_loaded:
            self.controller.set_lip_sync_progress(progress)

    def load_model(self, path: Path | str) -> None:
        model = Path(path).expanduser()
        if not model.is_file():
            return
        self._pending_model = model
        if self._page_loaded:
            self.controller.load_model(model)
            self._pending_model = None

    def reset_model(self) -> None:
        self._pending_model = None
        if self._page_loaded:
            self.controller.reset_avatar()

    def load_custom_character(self) -> None:
        """Restore the last imported model, keeping legacy VRM compatibility."""
        if self._pending_model and self._pending_model.is_file():
            self.controller.load_model(self._pending_model)
            self._pending_model = None
            return

        configured_path = SettingsStore().load().get("character_model_path", "")
        if configured_path:
            model = Path(configured_path).expanduser()
            if model.is_file():
                self.controller.load_model(model)
                return

        legacy_model = get_data_dir() / "characters" / "custom" / "character.vrm"
        if legacy_model.is_file():
            self.controller.load_model(legacy_model)
