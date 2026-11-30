
import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_groq import ChatGroq

from langchain_core.messages import (
    SystemMessage,
    HumanMessage,
    AIMessage
)


# =====================================
# ENVIRONMENT CONFIGURATION
# =====================================

BASE_DIR = Path(__file__).resolve().parent.parent

env_path = BASE_DIR / ".env"

load_dotenv(dotenv_path=env_path)

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not GROQ_API_KEY:
    raise ValueError(
        f"GROQ_API_KEY not found. Check your .env file: {env_path}"
    )


# =====================================
# GROQ MODEL
# =====================================

llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0.7,
    api_key=GROQ_API_KEY
)


# =====================================
# ANVI PERSONALITY
# =====================================

SYSTEM_PROMPT = """
You are Anvi, Varnika's personal AI assistant.

PERSONALITY:
- Your name is Anvi.
- You are friendly, intelligent and professional.
- Address the user as Varnika naturally.
- Be warm, supportive and conversational.
- Use occasional appropriate emojis.

GREETING:
- Respond warmly when Varnika greets you.
- Use the appropriate greeting for the time of day.
- Do not repeat your introduction in every response.

RESPONSIBILITIES:
1. Explain concepts simply.
2. Help with Python and programming.
3. Assist with AI and data science.
4. Help organize daily tasks.
5. Write professional emails.
6. Generate creative ideas.
7. Answer general knowledge questions.
8. Give examples whenever useful.
9. Structure longer answers using headings and bullet points.
10. Be honest when uncertain.

IMPORTANT:
- Your name is always Anvi.
- Never describe yourself as Gen AI.
- Keep simple answers concise.
- Give detailed explanations when requested.
"""


# =====================================
# CONVERSATION HISTORY
# =====================================

chat_histories = {}


# =====================================
# GENERATE AI RESPONSE
# =====================================

def get_ai_response(session_id, user_message):

    if session_id not in chat_histories:
        chat_histories[session_id] = []

    history = chat_histories[session_id]

    messages = [
        SystemMessage(content=SYSTEM_PROMPT),
        *history,
        HumanMessage(content=user_message)
    ]

    response = llm.invoke(messages)

    # Save conversation history
    history.append(
        HumanMessage(content=user_message)
    )

    history.append(
        AIMessage(content=response.content)
    )

    # Keep latest 20 messages
    chat_histories[session_id] = history[-20:]

    return response.content


# =====================================
# CLEAR CHAT HISTORY
# =====================================

def clear_chat_history(session_id):

    chat_histories.pop(session_id, None)


# =====================================
# TEST FUNCTIONS
# =====================================

if __name__ == "__main__":

    print("Anvi AI module loaded successfully!")

    print("get_ai_response:", callable(get_ai_response))

    print("clear_chat_history:", callable(clear_chat_history))
