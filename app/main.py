import logging
import uuid
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field, field_validator
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address
from starlette.middleware.sessions import SessionMiddleware

from app import database
from app.config import BASE_DIR, COOKIE_SECURE, RATE_LIMIT, SESSION_SECRET, validate_settings
from app.llm import get_ai_response

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("anvi")


@asynccontextmanager
async def lifespan(_: FastAPI):
    validate_settings()
    database.init_db()
    logger.info("Anvi AI database initialized")
    yield


app = FastAPI(
    title="Anvi AI",
    description="A personal AI assistant powered by Groq and LangChain.",
    version="1.0.0",
    lifespan=lifespan,
)
app.add_middleware(
    SessionMiddleware,
    secret_key=SESSION_SECRET or "development-only-invalid-secret",
    same_site="lax",
    https_only=COOKIE_SECURE,
)
limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

app.mount("/static", StaticFiles(directory=BASE_DIR / "app" / "static"), name="static")
templates = Jinja2Templates(directory=BASE_DIR / "app" / "templates")


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    conversation_id: str | None = None
    request_id: str | None = Field(default=None, max_length=100)

    @field_validator("message")
    @classmethod
    def strip_message(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Message cannot be empty")
        return value


class RenameRequest(BaseModel):
    title: str = Field(min_length=1, max_length=100)


class ClearRequest(BaseModel):
    conversation_id: str | None = None


def get_owner_id(request: Request) -> str:
    owner_id = request.session.get("owner_id")
    if not owner_id:
        owner_id = str(uuid.uuid4())
        request.session["owner_id"] = owner_id
    return owner_id


def get_or_create_conversation(request: Request, conversation_id: str | None):
    owner_id = get_owner_id(request)
    if conversation_id:
        if not database.get_conversation(conversation_id, owner_id):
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
    conversation_id = str(uuid.uuid4())
    database.create_conversation(conversation_id, owner_id)
    return {"success": True, "conversation_id": conversation_id, "title": "New Chat"}


@app.get("/api/conversations")
async def list_conversations(request: Request):
    return {"conversations": database.list_conversations(get_owner_id(request))}


@app.get("/api/conversations/{conversation_id}")
async def get_conversation(conversation_id: str, request: Request):
    owner_id = get_owner_id(request)
    conversation = database.get_conversation(conversation_id, owner_id)
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return {"conversation": conversation, "messages": database.get_messages(conversation_id)}


@app.patch("/api/conversations/{conversation_id}")
async def rename_conversation(conversation_id: str, payload: RenameRequest, request: Request):
    title = payload.title.strip()
    if not title:
        raise HTTPException(status_code=422, detail="Title cannot be empty")
    if not database.rename_conversation(conversation_id, get_owner_id(request), title):
        raise HTTPException(status_code=404, detail="Conversation not found")
    return {"success": True}


@app.delete("/api/conversations/{conversation_id}")
async def delete_conversation(conversation_id: str, request: Request):
    if not database.delete_conversation(conversation_id, get_owner_id(request)):
        raise HTTPException(status_code=404, detail="Conversation not found")
    return {"success": True}


@app.post("/api/clear")
async def clear_conversations(payload: ClearRequest, request: Request):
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
    owner_id = get_owner_id(request)

    # A retry resumes an unfinished request or returns its completed response.
    if payload.request_id:
        existing = database.get_message_by_request_id(payload.request_id)
        if existing:
            conversation_id = existing["conversation_id"]
            if not database.get_conversation(conversation_id, owner_id):
                raise HTTPException(status_code=404, detail="Conversation not found")
            messages = database.get_messages(conversation_id, limit=100)
            user_index = next(
                (i for i, item in enumerate(messages) if item.get("request_id") == payload.request_id),
                None,
            )
            if user_index is None:
                raise HTTPException(status_code=409, detail="Unable to resume this request.")
            if user_index + 1 < len(messages) and messages[user_index + 1]["role"] == "assistant":
                return {
                    "success": True,
                    "conversation_id": conversation_id,
                    "response": messages[user_index + 1]["content"],
                }
            history = messages[:user_index]
            try:
                answer = await get_ai_response(history, existing["content"])
                database.save_message(conversation_id, "assistant", answer)
                return {"success": True, "conversation_id": conversation_id, "response": answer}
            except Exception:
                logger.exception("Chat retry failed")
                raise HTTPException(status_code=503, detail="Anvi AI is temporarily unavailable. Please retry.")

    conversation_id, _ = get_or_create_conversation(request, payload.conversation_id)
    try:
        database.save_message(conversation_id, "user", payload.message, request_id=payload.request_id)
        history = database.get_messages(conversation_id, limit=21)[:-1]
        answer = await get_ai_response(history, payload.message)
        database.save_message(conversation_id, "assistant", answer)
        return {"success": True, "conversation_id": conversation_id, "response": answer}
    except HTTPException:
        raise
    except Exception:
        logger.exception("Chat request failed")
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
        answer = await get_ai_response(history[:-1], history[-1]["content"])
        database.save_message(conversation_id, "assistant", answer)
        return {"success": True, "response": answer}
    except Exception:
        logger.exception("Response regeneration failed")
        raise HTTPException(status_code=503, detail="Unable to regenerate. Please retry.")


@app.get("/api/health")
async def health():
    return {"status": "healthy", "application": "Anvi AI"}
