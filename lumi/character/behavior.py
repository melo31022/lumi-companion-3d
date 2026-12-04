from __future__ import annotations

import math
from typing import Any


ALLOWED_GAZES = {"user", "left", "right", "down", "away"}
ALLOWED_HEAD_ACTIONS = {"neutral", "tilt_left", "tilt_right", "nod_yes", "nod_no"}
ALLOWED_GESTURES = {
    "none", "explain", "small_wave", "thinking", "shrug", "open_hands", "agreement"
}
ALLOWED_POSTURES = {"relaxed", "attentive", "thinking", "upright"}

NEUTRAL_BEHAVIOR: dict[str, Any] = {
    "gaze": "user",
    "head": "neutral",
    "gesture": "none",
    "posture": "relaxed",
    "intensity": 0.0,
    "duration": 0.0,
}


def _bounded_number(value: Any, default: float, minimum: float, maximum: float) -> float:
    try:
        number = float(value)
    except (TypeError, ValueError, OverflowError):
        return default
    if not math.isfinite(number):
        return default
    return max(minimum, min(maximum, number))


def normalize_behavior(value: Any, intensity_scale: float = 1.0) -> dict[str, Any]:
    """Return a small, safe avatar command using only supported names and bounds."""
    if not isinstance(value, dict):
        return NEUTRAL_BEHAVIOR.copy()

    gaze_value = value.get("gaze", "user")
    head_value = value.get("head", "neutral")
    gesture_value = value.get("gesture", "none")
    posture_value = value.get("posture", "relaxed")
    gaze = gaze_value if isinstance(gaze_value, str) and gaze_value in ALLOWED_GAZES else "user"
    head = head_value if isinstance(head_value, str) and head_value in ALLOWED_HEAD_ACTIONS else "neutral"
    gesture = gesture_value if isinstance(gesture_value, str) and gesture_value in ALLOWED_GESTURES else "none"
    posture = posture_value if isinstance(posture_value, str) and posture_value in ALLOWED_POSTURES else "relaxed"

    normalized = {
        "gaze": gaze,
        "head": head,
        "gesture": gesture,
        "posture": posture,
    }
    has_action = (
        gaze != "user" or head != "neutral" or gesture != "none" or posture != "relaxed"
    )
    if not has_action:
        return {**NEUTRAL_BEHAVIOR, **normalized}

    scale = _bounded_number(intensity_scale, 1.0, 0.0, 1.0)
    intensity = _bounded_number(value.get("intensity", 0.72), 0.72, 0.0, 1.0)
    duration = _bounded_number(value.get("duration", 3.2), 3.2, 1.0, 8.0)
    return {
        **normalized,
        "intensity": round(intensity * scale, 3),
        "duration": round(duration, 2),
    }
