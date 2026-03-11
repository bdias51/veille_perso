import pytest

from src import config
from src.database import get_recent_titles, init_db, is_url_known, save_article


@pytest.fixture(autouse=True)
def use_test_db(tmp_path, monkeypatch):
    test_db = tmp_path / "test_veille.db"
    monkeypatch.setattr(config, "DB_PATH", test_db)
    init_db()
    yield


def test_init_db_creates_file():
    assert config.DB_PATH.exists()


def test_unknown_url():
    assert not is_url_known("https://example.com/new-article")


def test_save_and_detect_article():
    article = {
        "url": "https://example.com/test",
        "title": "Test Article",
        "source": "Test Source",
        "score": 8.0,
        "category": "ai",
    }
    save_article(article)
    assert is_url_known("https://example.com/test")


def test_duplicate_url_is_ignored():
    article = {
        "url": "https://example.com/dupe",
        "title": "Dupe Article",
        "source": "Test",
        "score": 5.0,
        "category": "dev",
    }
    save_article(article)
    save_article(article)
    assert is_url_known("https://example.com/dupe")


def test_get_recent_titles():
    article = {
        "url": "https://example.com/recent",
        "title": "Recent Article",
        "source": "Test",
        "score": 6.0,
        "category": "security",
    }
    save_article(article)
    titles = get_recent_titles(days=7)
    assert "Recent Article" in titles
