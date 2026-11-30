# Anvi AI

Personal AI assistant built with FastAPI + Groq + SQLite.

## Setup
```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env  # fill GROQ_API_KEY + SESSION_SECRET
python run.py