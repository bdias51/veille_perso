import logging
import re

from src import database

logger = logging.getLogger(__name__)


def normalize_word(word):
    if len(word) > 5 and word.endswith("ing"):
        return word[:-3]
    if len(word) > 4 and word.endswith("ed"):
        return word[:-2]
    if len(word) > 4 and word.endswith("es"):
        return word[:-2]
    if len(word) > 3 and word.endswith("s"):
        return word[:-1]
    if len(word) > 4 and word.endswith("e"):
        return word[:-1]
    return word


def normalize_title(title):
    cleaned = re.sub(r"[^\w\s]", " ", title.lower())
    return {normalize_word(word) for word in cleaned.split() if word}


def title_similarity(title_a, title_b):
    # jaccard tout bête
    words_a = normalize_title(title_a)
    words_b = normalize_title(title_b)

    if not words_a or not words_b:
        return 0.0

    intersection = words_a.intersection(words_b)
    union = words_a.union(words_b)
    return len(intersection) / len(union)


def deduplicate(articles):
    deduplicated = []
    recent_titles = database.get_recent_titles(days=7)
    batch_titles = []

    for article in articles:
        url = str(article.get("url", "")).strip()
        title = str(article.get("title", "")).strip()

        if not url or not title:
            continue

        if database.is_url_known(url):
            logger.debug("URL déjà connue, ignorée: %s", url)
            continue

        duplicate_found = False

        for recent_title in recent_titles:
            if title_similarity(title, recent_title) > 0.6:
                duplicate_found = True
                break

        if duplicate_found:
            continue

        for batch_title in batch_titles:
            if title_similarity(title, batch_title) > 0.6:
                duplicate_found = True
                break

        if duplicate_found:
            continue

        deduplicated.append(article)
        batch_titles.append(title)

    return deduplicated
