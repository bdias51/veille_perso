from src.analyzer import parse_llm_response


def test_parse_valid_json_response():
    text = '{"score": 8, "category": "ai"}'
    result = parse_llm_response(text)
    assert result is not None
    assert result["score"] == 8.0
    assert result["category"] == "ai"


def test_parse_response_with_extra_text():
    text = 'Here is my analysis:\n{"score": 7, "category": "dev"}\nHope this helps!'
    result = parse_llm_response(text)
    assert result is not None
    assert result["score"] == 7.0


def test_reject_invalid_score():
    text = '{"score": 15, "category": "ai"}'
    result = parse_llm_response(text)
    assert result is None


def test_reject_non_json_text():
    result = parse_llm_response("This is not JSON at all")
    assert result is None


def test_reject_missing_score():
    text = '{"category": "ai"}'
    result = parse_llm_response(text)
    assert result is None


def test_parse_json_in_code_fence():
    text = '```json\n{"score": 6, "category": "security"}\n```'
    result = parse_llm_response(text)
    assert result is not None
    assert result["score"] == 6.0
    assert result["category"] == "security"


def test_parse_score_as_string():
    text = '{"score": "7", "category": "devops"}'
    result = parse_llm_response(text)
    assert result is not None
    assert result["score"] == 7.0
    assert result["category"] == "devops"
