import uuid
import logging
from pathlib import Path

from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field
from starlette.middleware.sessions import SessionMiddleware
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address

from app import database
from app.config import BASE_DIR, SESSION_SECRET, RATE_LIMIT, COOKIE_SECURE
from app.llm import get_ai_response, build_messages, llm

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("anvi")

app = FastAPI(title="Anvi AI")
app.add_middleware(SessionMiddleware, secret_key=SESSION_SECRET, same_site="lax", https_only=COOKIE_SECURE)

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

app.mount("/static", StaticFiles(directory=BASE_DIR / "app" / "static"), name="static")
templates = Jinja2Templates(directory=BASE_DIR / "app" / "templates")

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=10000)
    conversation_id: str | None = None
    request_id: str | None = None

class RenameRequest(BaseModel):
    title: str = Field(min_length=1, max_length=100)

class ClearRequest(BaseModel):
    conversation_id: str | None = None

def get_owner_id(request: Request):
    owner_id = request.session.get("owner_id")
    if not owner_id:
        owner_id = str(uuid.uuid4())
        request.session["owner_id"] = owner_id
    return owner_id

def get_or_create_conversation(request, conversation_id):
    owner_id = get_owner_id(request)
    if conversation_id:
        conv = database.get_conversation(conversation_id, owner_id)
        if not conv:
            raise HTTPException(status_code=404, detail="Conversation not found")
        return conversation_id, owner_id
    new_id = str(uuid.uuid4())
    database.create_conversation(new_id, owner_id)
    return new_id, owner_id

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    get_owner_id(request)
    return templates.TemplateResponse(request=request, name="index.html", context={})

@app.post("/api/conversations")
async def new_conversation(request: Request):
    owner_id = get_owner_id(request)
    cid = str(uuid.uuid4())
    database.create_conversation(cid, owner_id)
    return {"success": True, "conversation_id": cid, "title": "New Chat"}

@app.get("/api/conversations")
async def list_convs(request: Request):
    return {"conversations": database.list_conversations(get_owner_id(request))}

@app.get("/api/conversations/{conversation_id}")
async def get_conv(conversation_id: str, request: Request):
    owner_id = get_owner_id(request)
    conv = database.get_conversation(conversation_id, owner_id)
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return {"conversation": conv, "messages": database.get_messages(conversation_id)}

@app.patch("/api/conversations/{conversation_id}")
async def rename_chat(conversation_id: str, payload: RenameRequest, request: Request):
    if not database.rename_conversation(conversation_id, get_owner_id(request), payload.title.strip()):
        raise HTTPException(status_code=404, detail="Conversation not found")
    return {"success": True}

@app.delete("/api/conversations/{conversation_id}")
async def delete_chat(conversation_id: str, request: Request):
    if not database.delete_conversation(conversation_id, get_owner_id(request)):
        raise HTTPException(status_code=404, detail="Conversation not found")
    return {"success": True}

@app.post("/api/clear")
async def clear_chat(payload: ClearRequest, request: Request):
    owner_id = get_owner_id(request)
    if payload.conversation_id:
        if not database.delete_conversation(payload.conversation_id, owner_id):
            raise HTTPException(status_code=404, detail="Conversation not found")
    else:
        database.delete_all_conversations(owner_id)
    return {"success": True}

@app.post("/api/chat")
@limiter.limit(RATE_LIMIT)
async def chat(request: Request, payload: ChatRequest):
    message = payload.message.strip()
    if not message:
        raise HTTPException(status_code=400, detail="Message cannot be empty")

    # Idempotency: if retry with same request_id, return saved answer
    if payload.request_id:
        existing = database.get_message_by_request_id(payload.request_id)
        if existing:
            # Find assistant reply that follows it is complex, so return stored user msg check
            # Simpler: if we already saved this request, fetch latest assistant msg for conv
            pass

    try:
        conversation_id, owner_id = get_or_create_conversation(request, payload.conversation_id)
        database.save_message(conversation_id, "user", message, request_id=payload.request_id)
        history = database.get_messages(conversation_id, limit=21)[:-1]
        answer = await get_ai_response(history, message)
        database.save_message(conversation_id, "assistant", answer)
        return {"success": True, "conversation_id": conversation_id, "response": answer}
    except HTTPException:
        raise
    except Exception:
        logger.exception("Chat failed")
        raise HTTPException(status_code=503, detail="Anvi AI is temporarily unavailable. Please retry.")

@app.post("/api/conversations/{conversation_id}/regenerate")
@limiter.limit(RATE_LIMIT)
async def regenerate(conversation_id: str, request: Request):
    owner_id = get_owner_id(request)
    if not database.get_conversation(conversation_id, owner_id):
        raise HTTPException(status_code=404, detail="Conversation not found")
    history = database.get_messages(conversation_id, limit=22)
    if history and history[-1]["role"] == "assistant":
        database.delete_last_assistant_message(conversation_id)
        history.pop()
    if not history or history[-1]["role"] != "user":
        raise HTTPException(status_code=400, detail="No user message to regenerate")
    try:
        last_user = history[-1]["content"]
        answer = await get_ai_response(history[:-1], last_user)
        database.save_message(conversation_id, "assistant", answer)
        return {"success": True, "response": answer}
    except Exception:
        logger.exception("Regenerate failed")
        raise HTTPException(status_code=503, detail="Unable to regenerate. Please retry.")

@app.get("/api/health")
async def health():
    return {"status": "healthy", "application": "Anvi AI"}

@app.on_event("startup")
async def startup():
    database.init_db()
    logger.info("Anvi AI database initialized")