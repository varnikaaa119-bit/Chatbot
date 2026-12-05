# NOVA — 3D Personal Assistant

NOVA is a browser-based personal AI assistant with an interactive **Three.js 3D orb**, a **FastAPI** backend, and a **Groq-powered LangChain agent**. It brings conversation, practical tools, session memory, and optional voice interaction together in one lightweight web application.

> Ask NOVA a question, manage your to-dos, save and search notes, check the weather, perform calculations, or look up current information on the web.

## Features

- **Interactive 3D experience** — an animated orb with ambient lighting, particles, orbital controls, and visual states that respond to NOVA's activity and replies.
- **AI agent with tool calling** — the LangChain agent can choose and execute tools, including multiple tool calls in a conversation.
- **Conversation memory** — messages are saved locally by session, allowing NOVA to use previous conversation context.
- **Productivity tools** — create, list, and complete to-do items; save notes and search saved notes.
- **Everyday utilities** — calculator, current date and time, and city-based weather lookup.
- **Web search** — retrieve web search results through DuckDuckGo.
- **Voice interaction** — speech recognition for microphone input where supported, and browser speech synthesis for spoken replies.
- **Live activity feedback** — the chat interface receives server-sent events for session setup, tool activity, tool results, and the final answer.
- **Responsive interface** — chat panel and 3D scene adapt to smaller screens.

## Tech stack

| Layer | Technologies |
|---|---|
| Backend | Python, FastAPI, Uvicorn, Pydantic |
| AI and orchestration | LangChain, langchain-groq, Groq API |
| Frontend | HTML, CSS, JavaScript, Three.js |
| Streaming | Server-Sent Events (SSE) |
| Voice | Web Speech API, SpeechSynthesis |
| Search and weather | duckduckgo-search, wttr.in |
| Local persistence | JSON files |

## Project structure

```text
ChatBot/
├── app/
│   ├── main.py              # FastAPI application and HTTP endpoints
│   ├── assistant.py         # NOVA prompt, Groq model, and agent/tool loop
│   ├── tools.py             # Calculator, to-dos, notes, search, weather, date/time
│   ├── memory_store.py      # JSON-based conversation session storage
│   └── static/
│       ├── index.html       # Web application page
│       ├── style.css        # Interface styling
│       └── app.js           # Three.js scene and chat/voice client
├── src/                     # Python package/source files
├── data/                    # Created at runtime for local JSON data
├── .env                     # Local secrets; create this yourself (not committed)
├── .gitignore
├── .python-version
├── pyproject.toml
├── requirements.txt
├── uv.lock
└── README.md
```

## Requirements

- Python **3.14 or newer** (the project currently declares `requires-python = ">=3.14"`).
- A [Groq API key](https://console.groq.com/keys).
- [uv](https://docs.astral.sh/uv/) (recommended) or pip.
- A modern browser. Chrome or Edge is recommended for microphone and speech features.
- An internet connection for the Groq API, Three.js CDN imports, web search, and weather lookup.

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/varnikaaa119-bit/Chatbot.git
cd Chatbot
```

### 2. Create and activate a virtual environment

**Using uv (recommended):**

```bash
uv sync
```

**Or using pip:**

Windows PowerShell:

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell blocks virtual-environment activation, run this in the current terminal session and activate again:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.\.venv\Scripts\Activate.ps1
```

### 3. Configure environment variables

Create a file named `.env` in the project root and add your own Groq API key:

```env
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=openai/gpt-oss-120b
MAX_TOKENS=1024
```

- `GROQ_API_KEY` is required for model requests.
- `GROQ_MODEL` is optional; the application defaults to `openai/gpt-oss-120b`.
- `MAX_TOKENS` is optional; the application defaults to `1024`.

**Keep your real `.env` file private. Never commit API keys or other secrets to GitHub.**

### 4. Start NOVA

If you installed dependencies with uv:

```bash
uv run uvicorn app.main:app --reload --port 8000
```

If you installed dependencies with pip and activated the virtual environment:

```bash
python -m uvicorn app.main:app --reload --port 8000
```

Open **http://127.0.0.1:8000** in Chrome or Edge.

To stop the development server, press `Ctrl + C` in the terminal.

## Using NOVA

1. Open the application in your browser.
2. Type a message in the chat box or use the microphone button if speech recognition is available.
3. Watch the interface show tool activity when NOVA uses a tool.
4. Use **new chat** to start a separate conversation session.
5. Toggle voice replies with the voice button.

Example requests:

- “Calculate 18% of 850.”
- “Add finish my project to my to-do list.”
- “Show me my to-do list.”
- “Mark task 1 as complete.”
- “Remember that I need to prepare for my interview.”
- “Search my notes for interview.”
- “What's the weather in Mumbai?”
- “Search the web for recent AI developments.”

## Available tools

| Tool | What it does |
|---|---|
| `calculator` | Evaluates mathematical expressions |
| `get_current_datetime` | Returns the current local date and time on the server |
| `add_todo` | Adds a task to the to-do list |
| `list_todos` | Lists saved tasks and completion status |
| `complete_todo` | Marks a task complete by its list number |
| `save_note` | Saves a titled note |
| `search_notes` | Searches saved notes by keyword |
| `web_search` | Searches the web using DuckDuckGo |
| `get_weather` | Retrieves current weather for a city using wttr.in |

To add a tool, define a LangChain tool in `app/tools.py` and include it in `get_tools()`.

## API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/` | Serves the NOVA web interface |
| `POST` | `/chat` | Accepts a message and streams session/tool/answer events using SSE |
| `POST` | `/new_session` | Creates a new conversation session |
| `GET` | `/health` | Returns a basic health status |

Example `POST /chat` request body:

```json
{
  "message": "What is 25 multiplied by 16?",
  "session_id": null
}
```

The response uses the `text/event-stream` media type. The first event provides the session ID; subsequent events report tool calls, tool results, the completed answer, and the end of the response.

## How it works

1. The browser sends the user's message and current session ID to the FastAPI `/chat` endpoint.
2. FastAPI starts the agent in a background thread and returns a Server-Sent Events response.
3. The agent loads the session history and sends the conversation to the configured Groq chat model with the available tools.
4. If the model requests a tool, NOVA executes it and sends the tool result back to the model. The agent allows up to six tool-call rounds for a message.
5. NOVA saves the updated conversation history and sends the final answer to the browser.
6. The frontend displays the answer with a typing animation and can read it aloud when voice replies are enabled.

## Local data and privacy

NOVA creates a `data/` directory when the application runs. It stores conversation session files, to-do items, and notes as local JSON files.

- Conversation history is stored per session; the assistant retains up to 40 messages in the saved history.
- To-do items and notes are stored locally in `todos.json` and `notes.json`.
- These JSON files are local application data. They are not a hosted database or cloud synchronization service.
- Do not store passwords, API keys, financial details, or other sensitive information in notes.
- The current application does not implement user authentication or multi-user access controls. Treat it as a local development application; add appropriate authentication, authorization, and secure storage before exposing it publicly.

## Troubleshooting

- **Model/API error:** Check that `.env` exists in the project root, `GROQ_API_KEY` is valid, and your network can reach Groq.
- **Module not found:** Activate the virtual environment and reinstall dependencies using `uv sync` or `pip install -r requirements.txt`.
- **Page does not load:** Confirm the Uvicorn server is running and open the local URL shown in the terminal.
- **3D scene does not appear:** Check your browser console and internet connection; Three.js is imported from a CDN.
- **Microphone button is missing or voice input does not work:** Speech recognition support varies by browser. Allow microphone access and try a current version of Chrome or Edge.
- **Weather or web search fails:** These features rely on external services and may be temporarily unavailable.

## Customization

- **Assistant personality and behavior:** Edit `SYSTEM_PROMPT` in `app/assistant.py`.
- **Model and response length:** Set `GROQ_MODEL` and `MAX_TOKENS` in `.env`.
- **Available tools:** Add or update functions in `app/tools.py`.
- **Orb colors and reply moods:** Update `moodFor()` and the Three.js scene in `app/static/app.js`.
- **Interface design:** Edit `app/static/index.html` and `app/static/style.css`.
- **Saved conversation length:** Adjust `MAX_STORED_MESSAGES` in `app/assistant.py`.

## Contributing

Suggestions, bug reports, and improvements are welcome. For substantial changes, consider opening an issue first so the proposed behavior can be discussed.

## License

No license has been specified for this repository yet. Unless a license is added, standard copyright applies and reuse or redistribution is not automatically permitted.
