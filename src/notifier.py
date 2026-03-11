import logging
from datetime import datetime

import pytz
import requests

from src import config

logger = logging.getLogger(__name__)


def build_message(articles):
    tz = pytz.timezone(config.TIMEZONE)
    date_label = datetime.now(tz).strftime("%d/%m/%Y")

    lines = [f"**Veille Tech - {date_label}**", ""]

    for idx, article in enumerate(articles, start=1):
        title = article.get("title", "Untitled")
        source = article.get("source", "")
        category = article.get("category", "other")
        score = int(float(article.get("score", 0)))
        url = article.get("url", "")

        lines.append(f"**{idx}. {title}**")
        lines.append(f"Catégorie: {category} | Score: {score}/10 | Source: {source}")
        lines.append(f"Lien: {url}")
        lines.append("")

    return "\n".join(lines).strip()


def send_to_discord(articles):
    if not config.DISCORD_WEBHOOK_URL:
        logger.error("DISCORD_WEBHOOK_URL vide, impossible d'envoyer")
        return False

    if not articles:
        logger.warning("Aucun article à envoyer sur Discord")
        return False

    message = build_message(articles)

    try:
        resp = requests.post(
            config.DISCORD_WEBHOOK_URL,
            json={"content": message},
            timeout=config.FETCH_TIMEOUT,
        )
    except requests.RequestException as exc:
        logger.error("Erreur d'envoi Discord: %s", exc)
        return False

    if resp.status_code == 204:
        logger.info("Notification Discord envoyée")
        return True

    logger.error("Discord a renvoyé %s: %s", resp.status_code, resp.text)
    return False
