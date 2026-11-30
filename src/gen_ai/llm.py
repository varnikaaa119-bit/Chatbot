
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.messages import (
    SystemMessage,
    HumanMessage,
    AIMessage
)

load_dotenv()

# Initialize Groq model
llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0.7
)

# System instruction
SYSTEM_PROMPT = "You are a helpful AI assistant."


# Store conversations separately by session
chat_histories = {}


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
    history.append(HumanMessage(content=user_message))
    history.append(AIMessage(content=response.content))

    return response.content


def clear_chat_history(session_id):

    chat_histories.pop(session_id, None)
