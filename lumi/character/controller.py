from __future__ import annotations

import json
from pathlib import Path
from typing import Any


class CharacterController:
    """Small Python-facing API shared by the prototype avatar and future VRM models."""

    def __init__(self, web_view: Any) -> None:
        self.web_view = web_view

    def set_emotion(self, emotion: str) -> None:
        allowed = {"neutral", "happy", "sad", "angry", "surprised", "thinking"}
        value = emotion if emotion in allowed else "neutral"
        self.web_view.page().runJavaScript(
            f"window.Lumi3D && window.Lumi3D.setEmotion({json.dumps(value)});"
        )

    def set_talking(self, talking: bool) -> None:
        self.web_view.page().runJavaScript(
            f"window.Lumi3D && window.Lumi3D.setTalking({str(bool(talking)).lower()});"
        )

    def load_vrm(self, path: Path) -> None:
        if not path.is_file():
            return
        self.web_view.page().runJavaScript(
            f"window.Lumi3D && window.Lumi3D.loadVRM({json.dumps(path.resolve().as_uri())});"
        )
