from typing import Literal
from bson.errors import InvalidId
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from rag import answer
from db import save_chat, set_feedback, recent_chats

app = FastAPI(title="Mortgage Doc Assistant API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class Question(BaseModel):
    question: str = Field(min_length=3, max_length=500)


class Feedback(BaseModel):
    chat_id: str
    value: Literal["up", "down"]


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/ask")
def ask(q: Question):
    text, results = answer(q.question)
    sources = [
        {"page": c["page"], "text": c["text"][:300], "score": round(s, 2)}
        for s, c in results
    ]
    chat_id = save_chat(q.question, text, sources)
    return {"id": chat_id, "question": q.question, "answer": text, "sources": sources}


@app.post("/feedback")
def feedback(f: Feedback):
    try:
        found = set_feedback(f.chat_id, f.value)
    except InvalidId:
        raise HTTPException(status_code=400, detail="Invalid chat id")
    if not found:
        raise HTTPException(status_code=404, detail="Chat not found")
    return {"status": "saved"}


@app.get("/history")
def history(limit: int = 10):
    return recent_chats(limit)
