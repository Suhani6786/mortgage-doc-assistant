
# 🏠 Mortgage Doc Assistant

**A grounded AI assistant that answers home-loan questions using only the CFPB *Your Home Loan Toolkit*, cites the page behind every answer, and declines questions the document doesn't cover.**

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-20232A?logo=react&logoColor=61DAFB)
![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?logo=javascript&logoColor=black)
![MongoDB](https://img.shields.io/badge/MongoDB-47A248?logo=mongodb&logoColor=white)
![Gemini](https://img.shields.io/badge/Google%20Gemini-8E75B2?logo=googlegemini&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-F7931E?logo=scikitlearn&logoColor=white)

🔗 **Live app (v2, React + FastAPI):** https://mortgage-doc-assistant.vercel.app
🔗 **Live prototype (v1, Streamlit):** https://mortgage-doc-assistant.streamlit.app/
📄 **API docs:** https://mortgage-doc-assistant.onrender.com/docs

*The first question on v2 may take ~30–60 seconds while the free backend server wakes up.*


## Versions

| Version | What it is | Run |
|---|---|---|
| **v2 (current)** | React + FastAPI + MongoDB + ML topic classifier | [live app](https://mortgage-doc-assistant.vercel.app) |
| **v1 prototype** | Single-file Streamlit app used to validate the RAG approach | `streamlit run app.py` · [live demo](https://mortgage-doc-assistant.streamlit.app/) |

![React UI](docs/screenshot.png)

---

## Why I built this

Lenders give every homebuyer the CFPB *Your Home Loan Toolkit*: 28 pages of accurate, free guidance that almost nobody reads all the way through. General chatbots will answer mortgage questions, but they can make things up and can't show where an answer came from. In lending, a confident wrong answer is worse than no answer.

This project narrows what the AI is allowed to say:

> **Every answer must be traceable to a page in the source document. If it can't be, the assistant says so instead of guessing.**

---

## Features

- **Retrieval-Augmented Generation (RAG):** answers are generated only from passages retrieved from the toolkit
- **Page citations:** every answer links to the pages it used; clicking a page shows the exact matched passage
- **Scope refusal:** off-topic questions (e.g. personal rate quotes) are declined instead of answered from general knowledge
- **ML topic classifier:** a scikit-learn model tags each question (credit, down payment, closing, etc.)
- **Feedback loop:** ▲ / ▼ ratings are stored in MongoDB with the question, answer, topic, and pages used
- **REST API:** FastAPI backend with input validation, usable by any frontend

---

## Architecture

```mermaid
flowchart LR
    subgraph Offline["Offline: run once"]
        A[CFPB PDF<br/>28 pages] --> B[Extract text<br/>pypdf]
        B --> C[Chunk<br/>150 words, 30 overlap]
        C --> D[Embed chunks<br/>Gemini embeddings]
    end

    subgraph Online["Online: every question"]
        U[React UI] -->|POST /ask| API[FastAPI]
        API --> T[Topic classifier<br/>scikit-learn]
        API --> R[Semantic search<br/>cosine similarity, top 4]
        D --> R
        R --> G[Gemini<br/>answer from chunks only]
        G --> API
        API --> M[(MongoDB Atlas<br/>chats + feedback)]
        API -->|answer + pages + topic| U
    end
```

### How one question is answered

1. **Ask:** the user sends a question from the React UI to `POST /ask`
2. **Classify:** the topic model predicts the question's topic
3. **Retrieve:** the question is embedded and compared to all 90 chunks with cosine similarity; the top 4 are kept
4. **Generate:** Gemini receives only those chunks, with instructions to answer from them, cite pages, or say *"I couldn't find that in the document"*
5. **Respond & log:** the answer, sources, and topic are returned and saved to MongoDB

---

## Tech stack

| Layer | Technology | Purpose |
|---|---|---|
| Frontend | React (Vite), JavaScript, HTML, CSS | Chat UI, topic chips, source panel, feedback |
| Backend | FastAPI, Pydantic | REST API, request validation, orchestration |
| Retrieval | Gemini embeddings, NumPy | Embed text, rank chunks by cosine similarity |
| Generation | Gemini API | Grounded answers with page citations |
| ML | scikit-learn (TF-IDF + Logistic Regression) | Topic classification |
| Database | MongoDB Atlas, PyMongo | Chat history, topics, feedback |
| Ingestion | pypdf | PDF text extraction and chunking |
| Prototype | Streamlit | v1 single-file demo |
| Hosting | Vercel (frontend), Render (backend) | Live deployment |

---

## Machine learning: topic classifier

| | |
|---|---|
| **Data** | 84 labeled questions across 6 topics (14 each): affordability, credit, choosing a loan, down payment, closing, after closing |
| **Features** | TF-IDF on unigrams and bigrams, English stop words removed |
| **Model** | Logistic Regression |
| **Evaluation** | Stratified 75/25 train/test split + 5-fold cross-validation |
| **Result** | **69% cross-validation accuracy** (±9%) |

The confusion matrix showed *credit* questions are classified almost perfectly, while *affordability* and *after closing* get mixed up the most. Comparing other feature settings gave 69–73%, within noise, so the clearest next improvement is **more labeled data**, not a more complex model.

Training code: [`train_classifier.py`](train_classifier.py) · Data: [`data/topic_data.csv`](data/topic_data.csv)

---

## API

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/health` | Health check |
| `POST` | `/ask` | `{"question": "..."}` → answer, sources (page, passage, score), topic, chat id |
| `POST` | `/feedback` | `{"chat_id": "...", "value": "up" \| "down"}` |
| `GET` | `/history?limit=10` | Most recent chats |

Questions are validated (3–500 characters). Invalid or unknown chat IDs return `400` / `404`. Interactive docs are available at `/docs`.

**Stored document (MongoDB):**
```json
{
  "question": "What is escrow?",
  "answer": "An escrow, or impound account, is ... (page 22)",
  "pages": [22, 24, 23, 24],
  "topic": "after_closing",
  "feedback": "up",
  "created_at": "2026-12-13T02:06:54Z"
}
```

---

## Evaluation

The RAG pipeline is tested with [`eval.py`](eval.py) on 10 questions: **8 the toolkit answers and 2 it doesn't** (e.g. *"What is the best stock to buy right now?"*), so both grounding and refusal are checked. Each in-scope answer is graded by hand against the cited page. Results: [`eval_results.md`](eval_results.md).

---

## Engineering challenges I solved

| Problem | Fix |
|---|---|
| Gemini model retired for new users (404) | Listed available models through the API and moved the model name into one variable |
| `CERTIFICATE_VERIFY_FAILED` connecting to MongoDB Atlas on macOS | Pointed PyMongo at certifi's CA bundle (`tlsCAFile=certifi.where()`) |
| Sentences split across chunk boundaries | 30-word overlap between consecutive chunks |
| Keyword search missed related wording ("pay upfront" vs "down payment") | Switched to embedding-based semantic search |
| PDF page numbers differ from the booklet's printed numbers | Cite PDF page numbers, which match what users see when they open the file |
| API keys must never reach the browser | Keys live in `.env` on the backend; React only talks to FastAPI |

---

## Project structure

```
mortgage-doc-assistant/
├── api.py                # FastAPI backend: /ask, /feedback, /history
├── rag.py                # Retrieval + grounded generation
├── search.py             # Cosine-similarity search over embeddings
├── embed.py              # Gemini embeddings
├── ingest.py             # PDF → overlapping chunks with page numbers
├── db.py                 # MongoDB storage
├── train_classifier.py   # Topic classifier training + evaluation
├── eval.py               # 10-question RAG evaluation
├── app.py                # v1 Streamlit prototype
├── data/                 # Toolkit PDF, chunks, embeddings, labeled questions
├── models/               # Trained topic model
└── frontend/             # React app (src/App.jsx, src/App.css)
```

---

## Run it locally

**Requirements:** Python 3.12+, Node.js 20+, a free [Gemini API key](https://aistudio.google.com/apikey), and a free [MongoDB Atlas](https://www.mongodb.com/cloud/atlas/register) cluster.

```bash
git clone https://github.com/Suhani6786/mortgage-doc-assistant.git
cd mortgage-doc-assistant

# Backend
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
echo "GEMINI_API_KEY=your_key" >> .env
echo "MONGODB_URI=your_mongodb_connection_string" >> .env
uvicorn api:app --reload            # http://127.0.0.1:8000/docs

# Frontend (new terminal)
cd frontend
npm install
npm run dev                         # http://localhost:5173
```

The chunks, embeddings, and trained model are included. To rebuild them: `python3 ingest.py`, `python3 embed.py`, `python3 train_classifier.py`.

---

## Limitations & next steps

- **One source document.** Next: support other public homebuyer guides.
- **Small evaluation sets.** 10 RAG questions and 84 classifier examples show the approach works but don't prove reliability. Next: expand both and use stored feedback to find failures.
- **In-memory vector search.** Fine for 90 chunks; a vector database (e.g. ChromaDB) would be needed for larger document sets.

---

## Disclaimer

Educational project. Answers restate public CFPB guidance and are not financial advice. Uses only a public government document; no personal or borrower data is collected or used.

---

**Suhani Sinha** · B.S. Information Technology (AI on Cloud), Oakland University · [LinkedIn](https://www.linkedin.com/in/suhani-sinha-137907314/) · [GitHub](https://github.com/Suhani6786)
