import logging
import sqlite3

from src import config

logger = logging.getLogger(__name__)

CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS articles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    url TEXT UNIQUE NOT NULL,
    title TEXT NOT NULL,
    source TEXT NOT NULL,
    score REAL,
    category TEXT,
    seen_at TEXT NOT NULL DEFAULT (datetime('now')),
    sent INTEGER NOT NULL DEFAULT 0
);
"""


def _connect():
    config.DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(config.DB_PATH)


def init_db():
    with _connect() as conn:
        conn.execute(CREATE_TABLE_SQL)


def is_url_known(url):
    with _connect() as conn:
        cursor = conn.execute("SELECT 1 FROM articles WHERE url = ? LIMIT 1", (url,))
        return cursor.fetchone() is not None


def save_article(article):
    with _connect() as conn:
        conn.execute(
            # ignore si l'url existe déjà
            """
            INSERT OR IGNORE INTO articles (url, title, source, score, category)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                str(article.get("url", "")),
                str(article.get("title", "")),
                str(article.get("source", "")),
                article.get("score"),
                str(article.get("category", "other")),
            ),
        )


def mark_as_sent(urls):
    if not urls:
        return

    placeholders = ", ".join(["?"] * len(urls))
    query = f"UPDATE articles SET sent = 1 WHERE url IN ({placeholders})"

    with _connect() as conn:
        conn.execute(query, urls)


def get_recent_titles(days=7):
    interval = f"-{days} days"
    with _connect() as conn:
        cursor = conn.execute(
            "SELECT title FROM articles WHERE seen_at >= datetime('now', ?)",
            (interval,),
        )
        rows = cursor.fetchall()

    return [row[0] for row in rows]


def cleanup_old_articles(days=30):
    interval = f"-{days} days"
    with _connect() as conn:
        cursor = conn.execute(
            "DELETE FROM articles WHERE seen_at < datetime('now', ?)",
            (interval,),
        )
        deleted = cursor.rowcount if cursor.rowcount != -1 else 0

    logger.info("Nettoyage base: %d article(s) supprimé(s)", deleted)
