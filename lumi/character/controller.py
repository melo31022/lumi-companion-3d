from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from lumi.character.behavior import normalize_behavior


class CharacterController:
    """Python bridge shared by the built-in avatar and imported 3D models."""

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

    def set_behavior_state(self, state: str) -> None:
        allowed = {"idle", "listening", "thinking", "speaking"}
        value = state if state in allowed else "idle"
        self.web_view.page().runJavaScript(
            f"window.Lumi3D && window.Lumi3D.setBehaviorState({json.dumps(value)});"
        )

    def apply_behavior(self, behavior: Any) -> None:
        command = normalize_behavior(behavior)
        payload = json.dumps(command, ensure_ascii=False, separators=(",", ":"))
        self.web_view.page().runJavaScript(
            f"window.Lumi3D && window.Lumi3D.applyBehaviorCommand({payload});"
        )

    def clear_behavior(self) -> None:
        self.apply_behavior({})

    def set_lip_sync_text(self, text: str) -> None:
        self.web_view.page().runJavaScript(
            f"window.Lumi3D && window.Lumi3D.setLipSyncText({json.dumps(str(text))});"
        )

    def set_lip_sync_progress(self, progress: float) -> None:
        value = max(0.0, min(1.0, float(progress)))
        self.web_view.page().runJavaScript(
            f"window.Lumi3D && window.Lumi3D.setLipSyncProgress({value:.6f});"
        )

    def set_performance_profile(self, profile: str) -> None:
        allowed = {"economy", "balanced", "quality"}
        value = profile if profile in allowed else "balanced"
        self.web_view.page().runJavaScript(
            f"window.Lumi3D && window.Lumi3D.setPerformanceProfile({json.dumps(value)});"
        )

    def load_model(self, path: Path) -> None:
        model_path = Path(path)
        if not model_path.is_file():
            return
        url = model_path.resolve().as_uri()
        self.web_view.page().runJavaScript(
            "window.Lumi3D && window.Lumi3D.loadModel("
            f"{json.dumps(url)}, {json.dumps(model_path.name)});"
        )

    def load_vrm(self, path: Path) -> None:
        """Backward-compatible alias for older settings and tests."""
        self.load_model(path)

    def reset_avatar(self) -> None:
        self.web_view.page().runJavaScript(
            "window.Lumi3D && window.Lumi3D.resetAvatar();"
        )
