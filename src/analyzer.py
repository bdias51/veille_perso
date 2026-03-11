import json
import logging
import re
import time

import requests

from src import config

logger = logging.getLogger(__name__)

PROMPT_TEMPLATE = """Rate this tech article for a developer interested in AI, software dev, security and devops.

Title: {title}
Source: {source}
Summary: {summary}

Answer with ONLY a JSON object like this, no markdown:
{{"score": <1-10>, "category": "<ai|dev|security|devops|other>"}}

Score guide:
- 8-10: really relevant, technical, actionable
- 5-7: interesting but general
- 1-4: off-topic or marketing"""


def parse_llm_response(text):
    """Essaie d'extraire le JSON du retour LLM."""
    text = text.strip()

    # des fois le modèle wrap dans ```json ... ```
    fence = re.search(r"```(?:json)?\s*(.*?)\s*```", text, re.DOTALL)
    if fence:
        text = fence.group(1)

    # essai direct
    try:
        data = json.loads(text)
    except (json.JSONDecodeError, TypeError):
        # fallback: chercher le premier {...}
        m = re.search(r"\{[^{}]+\}", text)
        if not m:
            return None
        try:
            data = json.loads(m.group())
        except (json.JSONDecodeError, TypeError):
            return None

    score = data.get("score")
    try:
        score = float(score)
    except (TypeError, ValueError):
        return None

    if not (1 <= score <= 10):
        return None

    cat = str(data.get("category", "other")).lower().strip()
    if cat not in ("ai", "dev", "security", "devops", "other"):
        cat = "other"

    return {"score": score, "category": cat}


def analyze_article(article):
    prompt = PROMPT_TEMPLATE.format(
        title=article.get("title", ""),
        source=article.get("source", ""),
        summary=article.get("summary", ""),
    )

    try:
        resp = requests.post(
            f"{config.OLLAMA_URL}/api/generate",
            json={
                "model": config.OLLAMA_MODEL,
                "prompt": prompt,
                "stream": False,
                "format": "json",
                "think": False,
                "options": {"temperature": 0.0, "num_predict": 80},
            },
            timeout=60,
        )
        resp.raise_for_status()
    except requests.RequestException as exc:
        logger.warning("Erreur d'analyse pour '%s': %s", article.get("title", ""), exc)
        return None

    try:
        payload = resp.json()
    except ValueError:
        logger.warning("Réponse JSON invalide d'Ollama pour '%s'", article.get("title", ""))
        return None

    # ollama renvoie le texte dans "response" ou parfois "thinking"
    llm_text = payload.get("response", "") or payload.get("thinking", "")
    parsed = parse_llm_response(llm_text)

    if not parsed:
        logger.warning("Réponse LLM non parsable pour '%s'", article.get("title", ""))
        return None

    return {**article, **parsed}


def analyze_articles(articles):
    results = []
    for article in articles:
        result = analyze_article(article)
        if result:
            results.append(result)
        time.sleep(0.5)  # pas spammer ollama
    return results
