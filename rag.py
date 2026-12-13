from embed import client
from search import search

MODEL = "gemini-3.5-flash-lite"


def answer(question, k=4):
    """Retrieve the best chunks, then ask Gemini to answer using only them."""
    results = search(question, k=k)

    context = "\n\n".join(f"[Page {c['page']}] {c['text']}" for _, c in results)

    prompt = f"""You are a helpful assistant for first-time homebuyers.
Answer the question using ONLY the context below, taken from the CFPB
"Your Home Loan Toolkit". If the answer is not in the context, say:
"I couldn't find that in the document."
Keep the answer simple (2-4 sentences) and cite pages like (page 9).

Context:
{context}

Question: {question}
Answer:"""

    response = client.models.generate_content(model=MODEL, contents=prompt)
    return response.text, results


if __name__ == "__main__":
    for q in ["What is escrow?",
              "How much should I put down on a house?",
              "Who won the Super Bowl?"]:
        text, sources = answer(q)
        print("\nQ:", q)
        print("A:", text)
        print("Sources: pages", sorted({c["page"] for _, c in sources}))
