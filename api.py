from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from rag import answer

app = FastAPI(title="Mortgage Doc Assistant API")

# Allow the React app (runs on port 5173) to call this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class Question(BaseModel):
    question: str = Field(min_length=3, max_length=500)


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
    return {"question": q.question, "answer": text, "sources": sources}
