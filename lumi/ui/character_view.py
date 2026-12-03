from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QUrl
from PySide6.QtWebEngineCore import QWebEngineSettings
from PySide6.QtWebEngineWidgets import QWebEngineView

from lumi.character.controller import CharacterController
from lumi.config import get_data_dir


class CharacterView(QWebEngineView):
    """Embedded Three.js viewport with an automatic test avatar and optional VRM."""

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

        self.setStyleSheet("border: 0; background: #171421;")
        self.controller = CharacterController(self)

        page = Path(__file__).resolve().parent / "web" / "index.html"
        self.load(QUrl.fromLocalFile(str(page)))

    def set_emotion(self, emotion: str) -> None:
        self.controller.set_emotion(emotion)

    def set_talking(self, talking: bool) -> None:
        self.controller.set_talking(talking)

    def load_custom_character(self) -> None:
        """Load a user-provided VRM from the writable per-user data directory."""
        model = get_data_dir() / "characters" / "custom" / "character.vrm"
        model.parent.mkdir(parents=True, exist_ok=True)

        # Also support a model placed beside the source package during development.
        if not model.is_file():
            source_model = (
                Path(__file__).resolve().parents[1]
                / "assets"
                / "characters"
                / "custom"
                / "character.vrm"
            )
            if source_model.is_file():
                model = source_model

        if model.is_file():
            self.controller.load_vrm(model)
