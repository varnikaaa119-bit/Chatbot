# Anvi AI — Personal AI Assistant

Anvi AI is a full-stack conversational assistant built with **FastAPI**, **LangChain**, **Groq**, and **SQLite**. It combines a clean, responsive chat interface with persistent, session-isolated conversation history.

[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/API-FastAPI-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![LLM-Groq](https://img.shields.io/badge/LLM-Groq-F55036)](https://groq.com/)

## Live demo

**Deployment status:** The production demo is being prepared on Render. A public URL will be added here after the first successful deployment.

## Screenshots

The following screenshots show the Anvi AI interface:

![Anvi AI interface preview 1](WhatsApp%20Image%202026-11-30%20at%204.50.31%20PM.jpeg)

![Anvi AI interface preview 2](WhatsApp%20Image%202026-11-30%20at%204.51.56%20PM.jpeg)

![Anvi AI interface preview 3](WhatsApp%20Image%202026-11-30%20at%204.53.11%20PM%20%281%29.jpeg)

## Features

- Conversational AI responses powered by a configurable Groq model.
- Persistent chat history stored in SQLite.
- Separate conversation workspaces per browser session.
- Create, reopen, rename, delete, and clear conversations.
- Regenerate the latest assistant response.
- Light and dark themes with a responsive mobile sidebar.
- Suggested prompts, typing feedback, copy response, and retry affordances.
- Session cookies, request validation, and API rate limiting.
- Health endpoint for deployment monitoring.

## Tech stack

| Layer | Technology |
| --- | --- |
| Backend | Python, FastAPI, Uvicorn |
| AI orchestration | LangChain, langchain-groq |
| Model provider | Groq |
| Persistence | SQLite |
| Frontend | HTML, CSS, vanilla JavaScript |
| Deployment | Render |

## Project structure

```text
Chatbot/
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
├── .env.example
├── .gitignore
├── render.yaml
├── requirements.txt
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
pip install -r requirements.txt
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

Set your own values:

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

Open [http://127.0.0.1:8000](http://127.0.0.1:8000).

API documentation is available at [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs), and the health check is [http://127.0.0.1:8000/api/health](http://127.0.0.1:8000/api/health).

## Deployment on Render

1. Push this repository to GitHub and create a new **Web Service** on Render.
2. Connect the repository; Render detects `render.yaml`.
3. Add `GROQ_API_KEY` and `SESSION_SECRET` as secret environment variables in the Render dashboard.
4. Deploy and verify the `/api/health` endpoint.

Use a persistent disk and set `DATABASE_PATH` to a file on that disk if conversation history must survive service restarts. SQLite on an ephemeral filesystem is not durable across redeploys.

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

## Security notes

- Keep credentials in environment variables; use the hosting provider's secret manager in production.
- The session secret must be unique and unpredictable.
- HTTPS deployments should use secure cookies.
- Conversation ownership is checked against the signed browser session.
- Configure a persistent disk for SQLite before relying on production history retention.

## Development checks

```bash
python -m compileall -q app run.py
python -m pip check
```

## Roadmap

- Automated API and browser integration tests.
- Streaming responses.
- Markdown rendering with safe HTML sanitization.
- User authentication and managed conversation export.

## Author

Created and maintained as a portfolio project by **Varnika Srivastava**.
