from src.feeds import fetch_all_feeds, strip_html


def test_strip_html_removes_tags():
    assert strip_html("<p>Hello <b>world</b></p>") == "Hello world"


def test_strip_html_handles_empty():
    assert strip_html("") == ""


def test_fetch_all_feeds_returns_list():
    articles = fetch_all_feeds()
    assert isinstance(articles, list)
    if articles:
        article = articles[0]
        assert "title" in article
        assert "url" in article
        assert "source" in article
