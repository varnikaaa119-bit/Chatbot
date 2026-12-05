
"""Simple JSON-file session memory for NOVA."""
import json
import os
import uuid

from langchain_core.messages import messages_from_dict, messages_to_dict

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
os.makedirs(DATA_DIR, exist_ok=True)


def _path(session_id: str) -> str:
    return os.path.join(DATA_DIR, f"session_{session_id}.json")


def new_session() -> str:
    sid = uuid.uuid4().hex[:12]
    with open(_path(sid), "w", encoding="utf-8") as f:
        json.dump({"messages": []}, f)
    return sid


def load_session(session_id: str):
    p = _path(session_id)
    if not os.path.exists(p):
        return []
    try:
        with open(p, encoding="utf-8") as f:
            data = json.load(f)
        return messages_from_dict(data["messages"])
    except Exception:
        return []


def save_session(session_id: str, messages) -> None:
    with open(_path(session_id), "w", encoding="utf-8") as f:
        json.dump({"messages": messages_to_dict(messages)}, f, ensure_ascii=False, indent=2)