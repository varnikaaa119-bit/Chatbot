# Anvi AI — Personal AI Assistant

Anvi AI is a full-stack conversational assistant built with **FastAPI**, **LangChain**, **Groq**, and **SQLite**. It pairs a polished, responsive chat experience with session-isolated conversation history.

[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/API-FastAPI-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![LLM-Groq](https://img.shields.io/badge/LLM-Groq-F55036)](https://groq.com/)
[![CI](https://github.com/varnikaaa119-bit/Chatbot/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/varnikaaa119-bit/Chatbot/actions/workflows/ci.yml)

## Live demo

**Try Anvi AI:** https://anvi-ai.onrender.com

- [Open the application](https://anvi-ai.onrender.com)
- [Service health check](https://anvi-ai.onrender.com/api/health)
- [Interactive API documentation](https://anvi-ai.onrender.com/docs)

The production web service is connected to this GitHub repository on the `main` branch. New commits pushed to `main` automatically trigger a Render deployment. The first request after an idle period can take a little longer while the free instance wakes up.

## Screenshots

![Anvi AI interface preview 1](WhatsApp%20Image%202026-11-30%20at%204.50.31%20PM.jpeg)

![Anvi AI interface preview 2](WhatsApp%20Image%202026-11-30%20at%204.51.56%20PM.jpeg)

![Anvi AI interface preview 3](WhatsApp%20Image%202026-11-30%20at%204.53.11%20PM%20%281%29.jpeg)

## Features

- Conversational AI responses powered by a configurable Groq model.
- Persistent chat history in SQLite, scoped to a signed browser session.
- Create, reopen, rename, delete, and clear conversations.
- Regenerate the latest assistant response and retry failed requests safely.
- Light and dark themes with a responsive mobile conversation sidebar.
- Suggested prompts, typing feedback, copy response, and character counter.
- Request validation, session cookies, API rate limiting, and ownership checks.
- Health endpoint and automated GitHub Actions checks.

## Tech stack

| Layer | Technology |
| --- | --- |
| Backend | Python, FastAPI, Uvicorn |
| AI orchestration | LangChain, langchain-groq |
| Model provider | Groq |
| Persistence | SQLite |
| Frontend | HTML, CSS, vanilla JavaScript |
| Tests / CI | pytest, GitHub Actions |
| Deployment | Render |

## Project structure

```text
Chatbot/
├── .github/workflows/ci.yml
├── app/
│   ├── static/
│   │   ├── css/style.css
│   │   ├── images/anvi.png
│   │   └── js/script.js
│   ├── templates/index.html
│   ├── config.py
│   ├── database.py
│   ├── llm.py
│   └── main.py
├── src/gen_ai/             # Learning / experimentation modules
├── tests/                  # Automated database and API tests
├── .env.example
├── render.yaml
├── requirements.txt
├── requirements-dev.txt
├── run.py
└── README.md
```

## Run locally

### 1. Requirements

- Python 3.11 or newer
- A [Groq API key](https://console.groq.com/keys)

### 2. Create and activate an environment

**Windows PowerShell**
```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements-dev.txt
```

### 4. Configure environment variables

Copy the template and edit `.env`:

**PowerShell**
```powershell
Copy-Item .env.example .env
```

**macOS / Linux**
```bash
cp .env.example .env
```

| Variable | Required | Description |
| --- | --- | --- |
| `GROQ_API_KEY` | Yes | Secret API key from Groq |
| `SESSION_SECRET` | Yes | Random secret of at least 32 characters |
| `GROQ_MODEL` | No | Model identifier; defaults to `openai/gpt-oss-120b` |
| `RATE_LIMIT` | No | Chat API limit; defaults to `20/minute` |
| `DATABASE_PATH` | No | SQLite file path; defaults to `anvi.db` |
| `COOKIE_SECURE` | No | Set `true` when served over HTTPS |

Generate a session secret locally with:

```bash
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

Never commit `.env`, API keys, database files, or production secrets.

### 5. Start the application

```bash
python run.py
```

Open http://127.0.0.1:8000. API documentation is at http://127.0.0.1:8000/docs, and the health check is at http://127.0.0.1:8000/api/health.

## Deployment

The GitHub repository is already connected to the Render web service:

- **Repository:** `varnikaaa119-bit/Chatbot`
- **Branch:** `main`
- **Service:** `anvi-ai`
- **Live URL:** https://anvi-ai.onrender.com
- **Auto-deploy:** enabled for new commits to `main`

For a new Render setup, connect the repository as a Web Service and use the included `render.yaml`. Configure `GROQ_API_KEY` as a secret environment variable in Render. The Blueprint generates `SESSION_SECRET`; never put either secret in Git.

SQLite data on an ephemeral filesystem may not survive redeploys or instance replacement. Attach persistent storage and set `DATABASE_PATH` to a location on that disk if production conversation history must be retained.

## API overview

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | `/` | Chat application |
| GET | `/api/health` | Health check |
| GET | `/api/conversations` | List this session's conversations |
| POST | `/api/conversations` | Create a conversation |
| GET | `/api/conversations/{id}` | Load a conversation and messages |
| PATCH | `/api/conversations/{id}` | Rename a conversation |
| DELETE | `/api/conversations/{id}` | Delete a conversation |
| POST | `/api/clear` | Clear one or all conversations |
| POST | `/api/chat` | Send a message |
| POST | `/api/conversations/{id}/regenerate` | Regenerate the latest response |

## Development and tests

Install the development dependencies and run:

```bash
python -m compileall -q app run.py
python -m pip check
python -m pytest -q
```

GitHub Actions runs compilation and the automated test suite for pushes to `main` and improvement branches, and for pull requests targeting `main`.

## Security and operational notes

- Keep credentials in environment variables; use the hosting provider's secret manager in production.
- Use a unique, unpredictable session secret and HTTPS secure cookies in production.
- Conversation ownership is checked against the signed browser session.
- API requests are validated and rate-limited.
- Configure persistent storage before relying on production history retention.

## Roadmap

- Streaming responses.
- Markdown rendering with safe HTML sanitization.
- User authentication and managed conversation export.

## Author

Created and maintained as a portfolio project by **Varnika Srivastava**.
