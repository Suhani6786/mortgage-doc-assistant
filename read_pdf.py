from pypdf import PdfReader

reader = PdfReader("data/home_loan_toolkit.pdf")
print("Total pages:", len(reader.pages))

pages = []
for i, page in enumerate(reader.pages):
    text = page.extract_text() or ""
    pages.append({"page": i + 1, "text": text})

print("\n--- Page 3 preview ---")
print(pages[2]["text"][:600])

total_words = sum(len(p["text"].split()) for p in pages)
print("\nTotal words:", total_words)
