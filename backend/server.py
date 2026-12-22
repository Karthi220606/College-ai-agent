from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage, ToolMessage
import os
import sqlite3
from pathlib import Path
from collegeai import Functions
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

DB_FILE = Path(__file__).resolve().parent / "chat.db"
MEMORY_LIMIT = 10      # how many earlier messages the AI sees
SHOW_LIMIT = 100       # how many messages the frontend loads on login


# ---------- storage (SQLite) ----------
def db():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with db() as conn:
        conn.execute(
            """CREATE TABLE IF NOT EXISTS messages (
                   id INTEGER PRIMARY KEY AUTOINCREMENT,
                   user_id TEXT NOT NULL,
                   role TEXT NOT NULL,
                   content TEXT NOT NULL,
                   created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
               )"""
        )
        conn.execute("CREATE INDEX IF NOT EXISTS idx_user ON messages(user_id, id)")


def save_message(user_id, role, content):
    with db() as conn:
        conn.execute(
            "INSERT INTO messages (user_id, role, content) VALUES (?, ?, ?)",
            (user_id, role, content),
        )


def load_messages(user_id, limit):
    with db() as conn:
        rows = conn.execute(
            "SELECT role, content FROM messages WHERE user_id = ? ORDER BY id DESC LIMIT ?",
            (user_id, limit),
        ).fetchall()
    return [dict(r) for r in reversed(rows)]


init_db()


# ---------- request models ----------
class question(BaseModel):
    user_message: str
    user_id: str = "guest"     # the logged-in user's email


load_dotenv()

llm = ChatGroq(
    model="openai/gpt-oss-120b",
    api_key=os.getenv("GROQ_API_KEY"),
    temperature=0,
    max_tokens=None,
    reasoning_format="parsed",
    timeout=None,
    max_retries=2
)

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

f = Functions()

tools = [f.findclass, f.login, f.findattendance, f.assignment, f.navigation, f.retrieve,
         f.canteens_prices, f.famous_food, f.price_list, f.search_college_data]
tool_map = {t.name: t for t in tools}

llm_with_tool = llm.bind_tools(tools)

SYSTEM_PROMPT = (
    "You are the HICET campus assistant. Use the earlier messages in this chat to understand "
    "short follow-up replies. For example, if you asked which department and the user replies "
    "'cse', treat it as the answer to your previous question and answer it. "
    "For questions about the college, departments, HODs, fees, hostels, canteens count or blocks, "
    "call search_college_data and answer only from it. Keep answers short and friendly."
)


@app.post("/chat")
def chat(question: question):
    user_id = question.user_id.strip().lower() or "guest"

    messages = [SystemMessage(content=SYSTEM_PROMPT)]
    for m in load_messages(user_id, MEMORY_LIMIT):
        if m["role"] == "user":
            messages.append(HumanMessage(content=m["content"]))
        else:
            messages.append(AIMessage(content=m["content"]))

    messages.append(HumanMessage(content=question.user_message))

    response = llm_with_tool.invoke(messages)

    while response.tool_calls:
        messages.append(response)

        for tool_call in response.tool_calls:
            selected_tool = tool_map[tool_call["name"]]
            result = selected_tool.invoke(tool_call["args"])

            messages.append(
                ToolMessage(
                    content=str(result),
                    tool_call_id=tool_call["id"]
                )
            )

        response = llm_with_tool.invoke(messages)

    reply = response.content

    save_message(user_id, "user", question.user_message)
    save_message(user_id, "assistant", reply)

    return reply


@app.get("/history")
def get_history(user_id: str):
    """Chat history of one user, oldest first."""
    return load_messages(user_id.strip().lower(), SHOW_LIMIT)


@app.delete("/history")
def clear_history(user_id: str):
    """Start a new chat: delete this user's stored messages."""
    with db() as conn:
        conn.execute("DELETE FROM messages WHERE user_id = ?", (user_id.strip().lower(),))
    return {"success": True}