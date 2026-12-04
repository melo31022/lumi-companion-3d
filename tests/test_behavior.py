from lumi.character.behavior import NEUTRAL_BEHAVIOR, normalize_behavior


def test_missing_or_invalid_behavior_returns_neutral():
    assert normalize_behavior(None) == NEUTRAL_BEHAVIOR
    assert normalize_behavior("wave") == NEUTRAL_BEHAVIOR


def test_behavior_rejects_unknown_actions_and_clamps_values():
    result = normalize_behavior({
        "gaze": "teleport",
        "head": "spin",
        "gesture": "super_jump",
        "posture": "unknown",
        "intensity": 50,
        "duration": 100,
    })
    assert result["gaze"] == "user"
    assert result["head"] == "neutral"
    assert result["gesture"] == "none"
    assert result["posture"] == "relaxed"
    assert result["intensity"] == 0
    assert result["duration"] == 0


def test_supported_behavior_is_normalized_and_scaled():
    result = normalize_behavior({
        "gaze": "left",
        "head": "tilt_right",
        "gesture": "explain",
        "posture": "attentive",
        "intensity": 0.9,
        "duration": 4.5,
    }, intensity_scale=0.5)
    assert result == {
        "gaze": "left",
        "head": "tilt_right",
        "gesture": "explain",
        "posture": "attentive",
        "intensity": 0.45,
        "duration": 4.5,
    }


def test_non_finite_numbers_fall_back_to_safe_defaults():
    result = normalize_behavior({
        "head": "nod_yes",
        "intensity": float("nan"),
        "duration": float("inf"),
    })
    assert result["head"] == "nod_yes"
    assert result["intensity"] == 0.72
    assert result["duration"] == 3.2
