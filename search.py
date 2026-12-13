import json
import numpy as np
from embed import embed_text

with open("data/embeddings.json") as f:
    chunks = json.load(f)

# Put all embeddings in a grid and normalize them
matrix = np.array([c["embedding"] for c in chunks])
matrix = matrix / np.linalg.norm(matrix, axis=1, keepdims=True)


def search(question, k=3):
    """Return the k chunks whose meaning is closest to the question."""
    q = np.array(embed_text(f"task: question answering | query: {question}"))
    q = q / np.linalg.norm(q)
    scores = matrix @ q                       # similarity score for every chunk
    top = np.argsort(scores)[::-1][:k]        # highest scores first
    return [(float(scores[i]), chunks[i]) for i in top]


if __name__ == "__main__":
    questions = [
        "What is escrow?",
        "How much money should I pay upfront when buying a house?",
        "What happens if I can't pay my mortgage?",
    ]
    for question in questions:
        print("\nQ:", question)
        for score, c in search(question):
            print(f"  {score:.2f} | page {c['page']} | {c['text'][:90]}...")
