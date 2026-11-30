import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "").strip()
SESSION_SECRET = os.getenv("SESSION_SECRET", "").strip()
GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b").strip()
RATE_LIMIT = os.getenv("RATE_LIMIT", "20/minute").strip()
DATABASE_PATH = os.getenv("DATABASE_PATH", "anvi.db").strip()
COOKIE_SECURE = os.getenv("COOKIE_SECURE", "false").lower() == "true"


def validate_settings() -> None:
    """Fail with an actionable message when required deployment settings are absent."""
    missing = []
    if not GROQ_API_KEY:
        missing.append("GROQ_API_KEY")
    if len(SESSION_SECRET) < 32:
        missing.append("SESSION_SECRET (at least 32 characters)")
    if missing:
        raise RuntimeError(
            "Missing or invalid environment settings: "
            + ", ".join(missing)
            + ". Configure them in .env or your hosting provider."
        )
