import logging
import sys
from datetime import datetime

from src import config
from src.analyzer import analyze_articles
from src.database import cleanup_old_articles, init_db, mark_as_sent, save_article
from src.dedup import deduplicate
from src.feeds import fetch_all_feeds
from src.notifier import send_to_discord
from src.scheduler import run_scheduler

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger(__name__)


def run_pipeline():
    logger.info("Lancement du pipeline quotidien")
    start = datetime.now()

    try:
        articles = fetch_all_feeds()
        logger.info("Récupération RSS: %d article(s)", len(articles))

        articles = deduplicate(articles)
        logger.info("%d article(s) après déduplication", len(articles))

        if not articles:
            logger.warning("Aucun article après déduplication, arrêt du pipeline")
            return

        articles = analyze_articles(articles)

        # on garde que ceux au dessus du score minimum
        articles = [a for a in articles if float(a.get("score", 0)) >= config.MIN_SCORE]
        articles.sort(key=lambda a: float(a["score"]), reverse=True)
        top = articles[: config.TOP_ARTICLES]

        if not top:
            logger.warning("Aucun article au-dessus du seuil minimum")
            return

        for a in top:
            save_article(a)

        if send_to_discord(top):
            mark_as_sent([a["url"] for a in top])
            logger.info("Envoi Discord réussi: %d article(s)", len(top))
        else:
            logger.error("Échec de l'envoi Discord")
    finally:
        cleanup_old_articles()
        elapsed = (datetime.now() - start).total_seconds()
        logger.info("Pipeline terminé en %.1f s", elapsed)


def main():
    logger.info("Démarrage de VeillePerso")

    if not config.DISCORD_WEBHOOK_URL:
        logger.error("DISCORD_WEBHOOK_URL pas configuré, vérifie le .env")
        sys.exit(1)

    init_db()

    if "--now" in sys.argv:
        logger.info("Mode exécution immédiate (--now)")
        run_pipeline()
    else:
        logger.info("Mode scheduler quotidien")
        run_scheduler(run_pipeline)


if __name__ == "__main__":
    main()
