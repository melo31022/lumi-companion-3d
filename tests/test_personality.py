from lumi.ai.personality import (
    MAX_CUSTOM_CONTEXT_CHARS,
    build_system_prompt,
    parse_assistant_output,
)


def test_parse_structured_response():
    parsed = parse_assistant_output('{"message":"Olá!","emotion":"happy"}')
    assert parsed == {"message": "Olá!", "emotion": "happy"}


def test_invalid_emotion_falls_back_to_neutral():
    parsed = parse_assistant_output('{"message":"Tudo bem?","emotion":"unknown"}')
    assert parsed["emotion"] == "neutral"


def test_plain_text_fallback():
    parsed = parse_assistant_output("Uma resposta sem JSON.")
    assert parsed == {"message": "Uma resposta sem JSON.", "emotion": "neutral"}


def test_custom_context_is_added_to_system_prompt():
    prompt = build_system_prompt("auto", [], "Lumi gosta de jogos indie.")
    assert "Lumi gosta de jogos indie." in prompt
    assert "User-defined context" in prompt


def test_custom_context_is_bounded():
    prompt = build_system_prompt("auto", [], "x" * (MAX_CUSTOM_CONTEXT_CHARS + 500))
    assert "x" * MAX_CUSTOM_CONTEXT_CHARS in prompt
    assert "x" * (MAX_CUSTOM_CONTEXT_CHARS + 1) not in prompt
