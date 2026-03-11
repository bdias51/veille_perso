import logging
import re
from datetime import datetime

import feedparser
import requests

from src import config

logger = logging.getLogger(__name__)

FEEDS = [
    {
        "name": "Hacker News",
        "url": "https://hnrss.org/frontpage?count=30",
        "category": "tech",
    },
    {
        "name": "Ars Technica",
        "url": "https://feeds.arstechnica.com/arstechnica/index",
        "category": "tech",
    },
    {
        "name": "TechCrunch",
        "url": "https://techcrunch.com/feed/",
        "category": "tech",
    },
    {
        "name": "dev.to",
        "url": "https://dev.to/feed",
        "category": "dev",
    },
    {
        "name": "Lobsters",
        "url": "https://lobste.rs/rss",
        "category": "dev",
    },
    {
        "name": "The Hacker News",  # le meilleur feed sécu
        "url": "https://feeds.feedburner.com/TheHackersNews",
        "category": "security",
    },
    {
        "name": "Krebs on Security",
        "url": "https://krebsonsecurity.com/feed/",
        "category": "security",
    },
]


def strip_html(text):
    return re.sub(r"<[^>]+>", "", text).strip()


def parse_entry_date(entry):
    date_tuple = entry.get("published_parsed") or entry.get("updated_parsed")
    if not date_tuple:
        return None
    try:
        return datetime(*date_tuple[:6]).isoformat()
    except (TypeError, ValueError):
        return None


def fetch_all_feeds():
    articles = []

    for feed in FEEDS:
        feed_name = feed["name"]
        feed_url = feed["url"]

        try:
            resp = requests.get(feed_url, timeout=config.FETCH_TIMEOUT)
            resp.raise_for_status()
            parsed = feedparser.parse(resp.content)
        except requests.RequestException as exc:
            logger.warning("Erreur récupération du flux %s: %s", feed_name, exc)
            continue
        except Exception as exc:
            logger.warning("Erreur parsing du flux %s: %s", feed_name, exc)
            continue

        if getattr(parsed, "bozo", False):
            bozo_exception = getattr(parsed, "bozo_exception", None)
            if bozo_exception is not None:
                logger.warning("Flux RSS malformé (%s): %s", feed_name, bozo_exception)

        for entry in parsed.get("entries", []):
            title = str(entry.get("title", "")).strip()
            url = str(entry.get("link", "")).strip()

            if not title or not url:
                continue

            raw_summary = str(entry.get("summary") or entry.get("description") or "")
            summary = strip_html(raw_summary)[:500]

            articles.append(
                {
                    "title": title,
                    "url": url,
                    "summary": summary,
                    "published": parse_entry_date(entry),
                    "source": feed_name,
                }
            )

    return articles
