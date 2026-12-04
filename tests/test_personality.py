from lumi.ai.personality import (
    MAX_CUSTOM_CONTEXT_CHARS,
    build_system_prompt,
    parse_assistant_output,
)


def test_parse_structured_response():
    parsed = parse_assistant_output(
        '{"message":"Olá!","emotion":"happy","behavior":{"gesture":"small_wave","intensity":0.8}}'
    )
    assert parsed["message"] == "Olá!"
    assert parsed["emotion"] == "happy"
    assert parsed["behavior"]["gesture"] == "small_wave"
    assert parsed["behavior"]["intensity"] == 0.8


def test_invalid_emotion_falls_back_to_neutral():
    parsed = parse_assistant_output('{"message":"Tudo bem?","emotion":"unknown"}')
    assert parsed["emotion"] == "neutral"


def test_plain_text_fallback():
    parsed = parse_assistant_output("Uma resposta sem JSON.")
    assert parsed["message"] == "Uma resposta sem JSON."
    assert parsed["emotion"] == "neutral"
    assert parsed["behavior"]["gesture"] == "none"


def test_custom_context_is_added_to_system_prompt():
    prompt = build_system_prompt("auto", [], "Lumi gosta de jogos indie.")
    assert "Lumi gosta de jogos indie." in prompt
    assert "User-defined context" in prompt


def test_custom_context_is_bounded():
    prompt = build_system_prompt("auto", [], "x" * (MAX_CUSTOM_CONTEXT_CHARS + 500))
    assert "x" * MAX_CUSTOM_CONTEXT_CHARS in prompt
    assert "x" * (MAX_CUSTOM_CONTEXT_CHARS + 1) not in prompt



def test_behavior_only_prompt_uses_nonverbal_json_contract():
    prompt = build_system_prompt("auto", [], behavior_only=True)
    assert '"behavior"' in prompt
    assert "Do not include a message" in prompt


def test_behavior_from_model_is_validated():
    parsed = parse_assistant_output(
        '{"message":"Oi","behavior":{"gesture":"teleport","intensity":9,"duration":99}}'
    )
    assert parsed["behavior"]["gesture"] == "none"
    assert parsed["behavior"]["intensity"] == 0
    assert parsed["behavior"]["duration"] == 0
