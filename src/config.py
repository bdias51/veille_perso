import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

# Chemins
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "veille.db"

# Ollama (local)
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://host.docker.internal:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen3:4b")

# Discord
DISCORD_WEBHOOK_URL = os.getenv("DISCORD_WEBHOOK_URL", "")

# Planification
SCHEDULE_HOUR = os.getenv("SCHEDULE_HOUR", "04:00")
TIMEZONE = os.getenv("TIMEZONE", "Europe/Paris")

# Veille
TOP_ARTICLES = int(os.getenv("TOP_ARTICLES", "5"))
MIN_SCORE = int(os.getenv("MIN_SCORE", "4"))
FETCH_TIMEOUT = int(os.getenv("FETCH_TIMEOUT", "15"))
