import json
import re
from pypdf import PdfReader

PDF_PATH = "data/home_loan_toolkit.pdf"
CHUNK_SIZE = 150      # words per chunk
OVERLAP = 30          # words repeated between chunks


def load_pages(path):
    """Read the PDF and return a list of {page, text}."""
    reader = PdfReader(path)
    pages = []
    for i, page in enumerate(reader.pages):
        text = page.extract_text() or ""
        text = re.sub(r"\s+", " ", text).strip()   # clean extra spaces/newlines
        if text:
            pages.append({"page": i + 1, "text": text})
    return pages


def chunk_pages(pages, size=CHUNK_SIZE, overlap=OVERLAP):
    """Split each page into overlapping word chunks, keeping the page number."""
    chunks = []
    step = size - overlap
    for p in pages:
        words = p["text"].split()
        for start in range(0, len(words), step):
            piece = words[start:start + size]
            if len(piece) >= 20:                     # skip tiny scraps
                chunks.append({
                    "id": f"p{p['page']}-{start}",
                    "page": p["page"],
                    "text": " ".join(piece),
                })
            if start + size >= len(words):           # reached end of page
                break
    return chunks


if __name__ == "__main__":
    pages = load_pages(PDF_PATH)
    chunks = chunk_pages(pages)

    with open("data/chunks.json", "w") as f:
        json.dump(chunks, f, indent=2)

    print("Pages with text:", len(pages))
    print("Chunks created:", len(chunks))

    print("\n--- Sample chunk ---")
    sample = chunks[10]
    print("ID:", sample["id"], "| Page:", sample["page"])
    print(sample["text"])

    print("\n--- Chunks that mention 'escrow' ---")
    for c in chunks:
        if "escrow" in c["text"].lower():
            print("Page", c["page"], "→", c["text"][:100], "...")
