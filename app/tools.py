
"""Tools that give NOVA real assistant capabilities."""
import json
import math
import os
import datetime as dt
import urllib.request
import urllib.parse

from langchain_core.tools import tool

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
os.makedirs(DATA_DIR, exist_ok=True)


def _load(name: str):
    p = os.path.join(DATA_DIR, name)
    if os.path.exists(p):
        try:
            with open(p, encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return []
    return []


def _save(name: str, data):
    with open(os.path.join(DATA_DIR, name), "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def _safe_eval(expression: str):
    env = {k: getattr(math, k) for k in dir(math) if not k.startswith("_")}
    env.update({"abs": abs, "round": round, "min": min, "max": max, "sum": sum})
    return eval(expression, {"__builtins__": {}}, env)  # noqa: S307 - sandboxed env


@tool
def calculator(expression: str) -> str:
    """Evaluate a math expression, e.g. '2*(3+4)**2', 'sqrt(16)/2', 'log10(1000)'."""
    try:
        return f"Result: {_safe_eval(expression.replace('^', '**').replace('x', '*'))}"
    except Exception as e:
        return f"I couldn't evaluate that ({e}). Check the expression."


@tool
def get_current_datetime() -> str:
    """Get the current date and time."""
    return dt.datetime.now().strftime("Today is %A, %d %B %Y and the time is %H:%M.")


@tool
def add_todo(task: str) -> str:
    """Add a task to the user's to-do list."""
    todos = _load("todos.json")
    todos.append({"task": task, "done": False, "added": str(dt.date.today())})
    _save("todos.json", todos)
    return f"Added to your to-do list: {task}"


@tool
def list_todos() -> str:
    """List all tasks in the user's to-do list."""
    todos = _load("todos.json")
    if not todos:
        return "Your to-do list is empty."
    return "\n".join(
        f"{'[x]' if t['done'] else '[ ]'} {i + 1}. {t['task']}"
        for i, t in enumerate(todos)
    )


@tool
def complete_todo(index: int) -> str:
    """Mark a to-do item as completed, using its 1-based index from list_todos."""
    todos = _load("todos.json")
    if 1 <= index <= len(todos):
        todos[index - 1]["done"] = True
        _save("todos.json", todos)
        return f"Completed: {todos[index - 1]['task']}"
    return f"There is no to-do item number {index}. Call list_todos first."


@tool
def save_note(title: str, content: str) -> str:
    """Save a note with a title and content so the user can find it later."""
    notes = _load("notes.json")
    notes.append({"title": title, "content": content, "date": str(dt.date.today())})
    _save("notes.json", notes)
    return f"Note saved: {title}"


@tool
def search_notes(query: str) -> str:
    """Search the user's saved notes by keyword."""
    notes = _load("notes.json")
    hits = [n for n in notes if query.lower() in (n["title"] + " " + n["content"]).lower()]
    if not hits:
        return f"No notes matching '{query}'."
    return "\n".join(f"- {n['title']} ({n['date']}): {n['content'][:200]}" for n in hits)


@tool
def web_search(query: str) -> str:
    """Search the web for current information, news or facts."""
    try:
        from duckduckgo_search import DDGS
        results = DDGS().text(query, max_results=4)
        if not results:
            return "No results found."
        return "\n".join(f"- {r['title']}: {r['body']} ({r['href']})" for r in results)
    except Exception as e:
        return f"Web search is unavailable right now: {e}"


@tool
def get_weather(city: str) -> str:
    """Get the current weather for a city name, e.g. 'Mumbai' or 'New York'."""
    try:
        url = "https://wttr.in/" + urllib.parse.quote(city) + "?format=j1"
        with urllib.request.urlopen(url, timeout=10) as r:
            data = json.loads(r.read().decode())
        cur = data["current_condition"][0]
        area = data["nearest_area"][0]
        place = area["areaName"][0]["value"] + ", " + area["country"][0]["value"]
        return (
            f"{place}: {cur['weatherDesc'][0]['value']}, {cur['temp_C']}°C "
            f"(feels like {cur['FeelsLikeC']}°C), humidity {cur['humidity']}%, "
            f"wind {cur['windspeedKmph']} km/h"
        )
    except Exception as e:
        return f"Couldn't fetch weather: {e}"


def get_tools():
    return [
        calculator,
        get_current_datetime,
        add_todo,
        list_todos,
        complete_todo,
        save_note,
        search_notes,
        web_search,
        get_weather,
    ]