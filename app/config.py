import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
SESSION_SECRET = os.getenv("SESSION_SECRET", "")
GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
RATE_LIMIT = os.getenv("RATE_LIMIT", "20/minute")
DATABASE_PATH = os.getenv("DATABASE_PATH", "anvi.db")
COOKIE_SECURE = os.getenv("COOKIE_SECURE", "false").lower() == "true"

if not GROQ_API_KEY:
    raise RuntimeError("GROQ_API_KEY is missing. Copy .env.example to .env")
if len(SESSION_SECRET) < 32:
    raise RuntimeError("SESSION_SECRET must be at least 32 characters")