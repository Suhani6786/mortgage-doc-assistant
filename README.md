cat > README.md << 'EOF'
# 🏠 Mortgage Doc Assistant

**🔗 Live demo: https://mortgage-doc-assistant.streamlit.app/**

A RAG (Retrieval-Augmented Generation) chatbot that answers home-loan questions
using **only** the CFPB *Your Home Loan Toolkit*, the booklet lenders give to
homebuyers. Every answer cites the page it came from, and questions that
aren't covered by the document are declined instead of guessed.

![App screenshot](docs/screenshot.png)

## How it works

```mermaid
flowchart LR
    A[CFPB PDF] --> B[Extract text<br/>pypdf]
    B --> C[Split into overlapping<br/>chunks + page numbers]
    C --> D[Embed chunks<br/>Gemini embeddings]
    Q[User question] --> E[Embed question]
    E --> F[Find top matching chunks<br/>cosine similarity]
    D --> F
    F --> G[Gemini answers using<br/>only those chunks]
    G --> H[Answer + page citations]
```

1. **Ingest:** read the 28-page PDF and split it into ~150-word chunks with 30-word overlap, keeping each chunk's page number.
2. **Embed:** convert each chunk into a vector with Gemini's embedding model.
3. **Retrieve:** embed the user's question and find the most similar chunks by meaning, not just keywords.
4. **Generate:** send those chunks to Gemini with instructions to answer only from them and cite pages.

## Tech stack
Python · Gemini API (generation + embeddings) · NumPy · pypdf · Streamlit

## Project structure
| File | Purpose |
|---|---|
| `ingest.py` | Reads the PDF and creates overlapping chunks |
| `embed.py` | Creates embeddings for every chunk |
| `search.py` | Semantic search (cosine similarity) |
| `rag.py` | Retrieval + grounded answer generation |
| `app.py` | Streamlit chat interface |
| `eval.py` | 10-question evaluation, including out-of-scope questions |

## Run it locally
```bash
git clone https://github.com/Suhani6786/mortgage-doc-assistant.git
cd mortgage-doc-assistant
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
echo "GEMINI_API_KEY=your_key_here" > .env
python3 ingest.py
python3 embed.py
streamlit run app.py
```

## Evaluation
Tested on 10 questions: 8 answerable from the document and 2 that are not.
See [`eval_results.md`](eval_results.md) for every question, answer, and grade.

## Limitations & next steps
- Uses one public document. It is not financial advice and was never given personal data.
- Some PDF text has spacing glitches from the original layout.
- Next: support uploading other public guides, and add a vector database (e.g. ChromaDB) for larger document sets.
EOF
