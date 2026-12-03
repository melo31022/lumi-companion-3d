from lumi.ai.personality import parse_assistant_output


def test_parse_structured_response():
    parsed = parse_assistant_output('{"message":"Olá!","emotion":"happy"}')
    assert parsed == {"message": "Olá!", "emotion": "happy"}


def test_invalid_emotion_falls_back_to_neutral():
    parsed = parse_assistant_output('{"message":"Tudo bem?","emotion":"unknown"}')
    assert parsed["emotion"] == "neutral"


def test_plain_text_fallback():
    parsed = parse_assistant_output("Uma resposta sem JSON.")
    assert parsed == {"message": "Uma resposta sem JSON.", "emotion": "neutral"}
