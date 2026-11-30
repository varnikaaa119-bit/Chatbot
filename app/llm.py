from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from app.config import GROQ_API_KEY, GROQ_MODEL

llm = ChatGroq(
    model=GROQ_MODEL,
    groq_api_key=GROQ_API_KEY,
    temperature=0.7,
    max_tokens=2048,
    timeout=60,
    max_retries=2,
)

SYSTEM_PROMPT = """You are Anvi, a personal AI assistant.
- Be friendly, intelligent, professional and supportive.
- Use previous conversation messages when relevant.
- Never invent facts. Be transparent when uncertain.
- Use headings and bullet points for longer answers.
- Keep simple answers concise.
- Never claim to have performed actions you have not performed.
"""

def build_messages(history, user_message):
    messages = [SystemMessage(content=SYSTEM_PROMPT)]
    for item in history[-20:]:
        if item["role"] == "user":
            messages.append(HumanMessage(content=item["content"]))
        elif item["role"] == "assistant":
            messages.append(AIMessage(content=item["content"]))
    messages.append(HumanMessage(content=user_message))
    return messages

async def get_ai_response(history, user_message):
    messages = build_messages(history, user_message)
    response = await llm.ainvoke(messages)
    content = response.content
    if not isinstance(content, str):
        content = str(content)
    content = content.strip()
    if not content:
        raise RuntimeError("Groq returned an empty response.")
    return content