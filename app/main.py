
from pathlib import Path
import logging

from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field
from starlette.concurrency import run_in_threadpool

from app.llm import get_ai_response, clear_chat_history

# Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Project directory
BASE_DIR = Path(__file__).resolve().parent

# FastAPI application
app = FastAPI(title="Anvi AI Assistant")

# Static files
app.mount(
    "/static",
    StaticFiles(directory=str(BASE_DIR / "static")),
    name="static"
)

# HTML templates
templates = Jinja2Templates(
    directory=str(BASE_DIR / "templates")
)


# Request models
class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    session_id: str = Field(min_length=1)


class ClearRequest(BaseModel):
    session_id: str = Field(min_length=1)


# Homepage
@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={}
    )


# Health check
@app.get("/health")
async def health():
    return {
        "status": "ok",
        "message": "Anvi AI server is running"
    }


# Chat API
@app.post("/api/chat")
async def chat(data: ChatRequest):

    message = data.message.strip()

    if not message:
        raise HTTPException(
            status_code=400,
            detail="Please enter a message."
        )

    try:
        response = await run_in_threadpool(
            get_ai_response,
            data.session_id,
            message
        )

        return {
            "response": response,
            "status": "success"
        }

    except Exception:
        logger.exception("Anvi AI response generation failed")

        raise HTTPException(
            status_code=500,
            detail="Anvi could not generate a response. Please try again."
        )


# Clear conversation API
@app.post("/api/clear")
async def clear_chat(data: ClearRequest):

    try:
        clear_chat_history(data.session_id)

        return {
            "status": "success",
            "message": "Conversation cleared successfully."
        }

    except Exception:
        logger.exception("Failed to clear conversation")

        raise HTTPException(
            status_code=500,
            detail="Could not clear the conversation."
        )
