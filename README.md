
readme - # NOVA — 3D Personal Assistant

Your simple test.py chatbot, rebuilt into a full personal-assistant app:
an interactive *Three.js 3D interface* with a reactive orb, plus a *LangChain + Groq brain*
with memory, tools and streaming responses.

## Features

- 🌐 *Interactive 3D interface* — a glowing orb that breathes, spins, pulses while speaking,
  changes color with the mood of its reply, and can be poked (click it). Drag to orbit.
- 🧠 *Agent logic* — the model decides when to call tools and chains multiple calls
  (e.g. list your to-dos, then complete one by number).
- 💾 *Session memory* — every conversation is saved per session in data/session_*.json
  (last 40 messages), so NOVA remembers context across messages.
- 🛠️ *Built-in tools*: calculator, date/time, to-do list, notes ("remember this…"),
  web search, weather (no API key needed — wttr.in).
- 🔊 *Voice in/out* — microphone input (Web Speech API) and spoken replies (speechSynthesis).
- ⚡ *Streaming UI* — tool activity shown live in the chat, answer typed out word by word.
- 📱 *Responsive* — panel + orb stack on mobile.

## Project structure


ai_personal_assistant/
├── app/
│   ├── main.py          # FastAPI app: serves the 3D frontend + /chat SSE endpoint
│   ├── assistant.py     # NOVA's brain: system prompt, tool-calling loop, memory
│   ├── tools.py         # calculator, todos, notes, web search, weather, datetime
│   ├── memory_store.py  # JSON session persistence (messages_to_dict / from_dict)
│   └── static/          # index.html, style.css, app.js (Three.js scene + chat client)
├── .env.example
├── requirements.txt
└── data/                # auto-created: sessions, todos.json, notes.json


## Run it (you already use uv)

powershell
# from your ChatBot project folder (merge these folders/files in)
uv add fastapi "uvicorn[standard]" pydantic langchain-groq langchain-core python-dotenv duckduckgo-search

# or with pip
pip install -r requirements.txt

copy .env.example .env     # then paste your GROQ_API_KEY into .env

uv run uvicorn app.main:app --reload --port 8000
# or: python -m uvicorn app.main:app --reload --port 8000


Open http://localhost:8000 in Chrome/Edge (best for voice features).

## How the brain works

1. Your message + saved session history is sent to ChatGroq (openai/gpt-oss-120b)
   with tools bound via bind_tools.
2. If the model returns tool_calls, NOVA executes them (max 6 rounds), streams each
   tool call + result to the UI, feeds results back as `ToolMessage`s.
3. The final answer is streamed as an SSE done event, typed out in the chat,
   spoken aloud, and used to tint the orb's color.

## Customize

- *Personality* — edit SYSTEM_PROMPT in app/assistant.py.
- *New tools* — add a @tool function in app/tools.py, then include it in get_tools().
- *Orb mood colors* — edit moodFor() in app/static/app.js.
- *Memory length* — MAX_STORED_MESSAGES in app/assistant.py.

## Notes

- Weather uses wttr.in (free, keyless). Web search uses duckduckgo-search.
- Voice input needs Chrome/Edge and a mic permission; everything else works in any browser.
- Keep .env out of git (add it to .gitignore).


env- GROQ_API_KEY=gsk_paste_your_key_here
GROQ_MODEL=openai/gpt-oss-120b
MAX_TOKENS=1024

