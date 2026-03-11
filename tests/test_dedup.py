from src.dedup import title_similarity


def test_identical_titles():
    assert title_similarity("Hello World", "Hello World") == 1.0


def test_completely_different_titles():
    score = title_similarity("Python Tutorial", "Cooking Recipes Guide")
    assert score < 0.3


def test_similar_titles():
    score = title_similarity(
        "New Python 3.13 Release Available",
        "Python 3.13 Has Been Released",
    )
    assert score > 0.4


def test_empty_title():
    assert title_similarity("", "Something") == 0.0
    assert title_similarity("", "") == 0.0
