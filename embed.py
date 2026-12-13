import json
import os
import time
from dotenv import load_dotenv
from google import genai

load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY")
if not API_KEY:
    import streamlit as st
    API_KEY = st.secrets["GEMINI_API_KEY"]
client = genai.Client(api_key=API_KEY)
EMBED_MODEL = "gemini-embedding-2"


def embed_text(text):
    """Turn text into a list of numbers (an embedding)."""
    for attempt in range(5):
        try:
            result = client.models.embed_content(model=EMBED_MODEL, contents=text)
            return result.embeddings[0].values
        except Exception as e:
            if "429" in str(e):                  # free-tier speed limit hit
                print("  Rate limit - waiting 20 seconds...")
                time.sleep(20)
            else:
                raise
    raise RuntimeError("Embedding failed after 5 tries")


if __name__ == "__main__":
    with open("data/chunks.json") as f:
        chunks = json.load(f)

    for i, c in enumerate(chunks):
        c["embedding"] = embed_text(f"title: none | text: {c['text']}")
        print(f"Embedded {i + 1}/{len(chunks)} (page {c['page']})")

    with open("data/embeddings.json", "w") as f:
        json.dump(chunks, f)

    print("\nDone! Each chunk is now", len(chunks[0]["embedding"]), "numbers long.")
