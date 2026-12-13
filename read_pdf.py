from pypdf import PdfReader

reader = PdfReader("data/home_loan_toolkit.pdf")
print("Total pages:", len(reader.pages))

pages = []                                  # list of dictionaries (Day 2!)
for i, page in enumerate(reader.pages):
    text = page.extract_text() or ""
    pages.append({"page": i + 1, "text": text})

# Show a preview of page 3
print("\n--- Page 3 preview ---")
print(pages[2]["text"][:600])

# Count words in the whole document
total_words = sum(len(p["text"].split()) for p in pages)
print("\nTotal words:", total_words)
