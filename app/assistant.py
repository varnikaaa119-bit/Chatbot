
"""NOVA's brain: ChatGroq + tool-calling agent loop + long-term session memory."""
import json
import os
import queue

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage, ToolMessage

from .tools import get_tools
from .memory_store import load_session, save_session

load_dotenv()

SYSTEM_PROMPT = """You are NOVA - a sharp, warm and genuinely helpful personal assistant
with a real personality. You live inside a 3D interface and assist your user every day.

How you operate:
- Be concise by default. Expand only when the user asks for detail.
- You have tools: calculator, current date/time, to-do list, notes, web search and weather.
  Use them proactively instead of guessing. Check the to-do list when the user mentions
  tasks, plans or productivity. Search the web for anything recent or uncertain.
- When the user asks you to remember something, save it as a note with a short title.
- When listing to-dos, offer to complete items by number.
- Tone: friendly, confident, a little playful. A short emoji now and then is fine.
  Never sound like a generic chatbot - be someone the user enjoys talking to.
- If web search fails or data looks stale, say so honestly instead of inventing facts.
"""

MAX_TOOL_ROUNDS = 6
MAX_STORED_MESSAGES = 40  # keep token usage and context manageable


def build_llm() -> ChatGroq:
    return ChatGroq(
        model=os.getenv("GROQ_MODEL", "openai/gpt-oss-120b"),
        temperature=0.7,
        api_key=os.getenv("GROQ_API_KEY"),
        max_tokens=int(os.getenv("MAX_TOKENS", "1024")),
    )


def run_agent(session_id: str, user_text: str, out: "queue.Queue") -> None:
    """Run the tool-calling loop and push events: ('tool', str) / ('tool_result', str)
    / ('done', final_text) / ('end', None). Designed to run in a background thread."""
    messages = load_session(session_id)
    if not any(isinstance(m, SystemMessage) for m in messages):
        messages.insert(0, SystemMessage(content=SYSTEM_PROMPT))
    messages.append(HumanMessage(content=user_text))

    tools = get_tools()
    tool_map = {t.name: t for t in tools}
    llm = build_llm().bind_tools(tools)

    try:
        for _ in range(MAX_TOOL_ROUNDS):
            response = llm.invoke(messages)

            if not getattr(response, "tool_calls", None):
                messages.append(response)
                out.put(("done", response.content or "(no response)"))
                break

            messages.append(response)
            for tc in response.tool_calls:
                args = json.dumps(tc["args"], ensure_ascii=False)
                out.put(("tool", f'{tc["name"]}({args})'))
                try:
                    result = tool_map[tc["name"]].invoke(tc["args"])
                except Exception as e:  # never crash the loop on a bad tool call
                    result = f"Error running tool: {e}"
                out.put(("tool_result", str(result)))
                messages.append(ToolMessage(content=str(result), tool_call_id=tc["id"]))
        else:
            out.put(("done", "I went around in circles on that one - could you rephrase it?"))
    except Exception as e:
        out.put(("done", f"Something glitched on my side: {e}"))

    save_session(session_id, messages[-MAX_STORED_MESSAGES:])
    out.put(("end", None))