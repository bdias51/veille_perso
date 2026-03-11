import logging
import time

import schedule

from src import config

logger = logging.getLogger(__name__)


def run_scheduler(job_func):
    schedule.every().day.at(config.SCHEDULE_HOUR).do(job_func)
    logger.info("Job planifié à %s (%s)", config.SCHEDULE_HOUR, config.TIMEZONE)
    logger.info("Scheduler démarré, en attente de la prochaine exécution")

    while True:
        schedule.run_pending()
        time.sleep(30)
