from unittest.mock import MagicMock, patch

from src.notifier import build_message, send_to_discord


def test_build_message_format():
    articles = [
        {
            "title": "Test Article",
            "url": "https://example.com/test",
            "source": "Test Source",
            "score": 8.0,
            "category": "ai",
        }
    ]
    message = build_message(articles)
    assert "Test Article" in message
    assert "https://example.com/test" in message
    assert "ai" in message
    assert "8" in message
    assert "Test Source" in message


def test_build_message_contains_date():
    articles = [
        {
            "title": "Test",
            "url": "https://example.com",
            "source": "Test",
            "score": 7.0,
            "category": "dev",
        }
    ]
    message = build_message(articles)
    assert "Veille Tech" in message


@patch("src.notifier.requests.post")
def test_send_to_discord_success(mock_post):
    mock_post.return_value = MagicMock(status_code=204)
    articles = [
        {
            "title": "Test",
            "url": "https://example.com",
            "source": "Test",
            "score": 7.0,
            "category": "dev",
        }
    ]
    with patch("src.notifier.config") as mock_config:
        mock_config.DISCORD_WEBHOOK_URL = "https://discord.com/api/webhooks/fake"
        mock_config.TIMEZONE = "Europe/Paris"
        mock_config.FETCH_TIMEOUT = 15
        assert send_to_discord(articles) is True


@patch("src.notifier.requests.post")
def test_send_to_discord_failure(mock_post):
    mock_post.return_value = MagicMock(status_code=500, text="error")
    articles = [
        {
            "title": "Test",
            "url": "https://example.com",
            "source": "Test",
            "score": 7.0,
            "category": "dev",
        }
    ]
    with patch("src.notifier.config") as mock_config:
        mock_config.DISCORD_WEBHOOK_URL = "https://discord.com/api/webhooks/fake"
        mock_config.TIMEZONE = "Europe/Paris"
        mock_config.FETCH_TIMEOUT = 15
        assert send_to_discord(articles) is False
