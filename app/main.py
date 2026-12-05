"""FastAPI backend for NOVA: serves the 3D frontend and streams chat events."""
import json
import os
import queue
import threading

from fastapi import FastAPI
from fastapi.responses import StreamingResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from .assistant import run_agent
from .memory_store import new_session

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app = FastAPI(title="NOVA - 3D Personal Assistant", version="1.0")
app.mount("/static", StaticFiles(directory=os.path.join(BASE_DIR, "static")), name="static")


class ChatRequest(BaseModel):
    message: str
    session_id: str | None = None


@app.get("/")
def home():
    return FileResponse(os.path.join(BASE_DIR, "static", "index.html"))


@app.post("/chat")
def chat(req: ChatRequest):
    sid = req.session_id or new_session()
    out: "queue.Queue" = queue.Queue()
    threading.Thread(target=run_agent, args=(sid, req.message, out), daemon=True).start()

    def stream():
        yield "data: " + json.dumps({"type": "session", "session_id": sid}) + "\n\n"
        while True:
            kind, payload = out.get()
            yield "data: " + json.dumps({"type": kind, "text": payload}, ensure_ascii=False) + "\n\n"
            if kind == "end":
                break

    return StreamingResponse(stream(), media_type="text/event-stream")


@app.post("/new_session")
def reset():
    return {"session_id": new_session()}


@app.get("/health")
def health():
    return {"status": "ok", "assistant": "NOVA"}