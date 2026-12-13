import time
from rag import answer

IN_DOC = [
    "How do I figure out what monthly payment I can afford?",
    "How does my credit score affect my mortgage?",
    "What is the difference between a fixed rate and an adjustable rate?",
    "What are points and should I pay them?",
    "Why should I shop with more than one lender?",
    "What is a Loan Estimate?",
    "What is private mortgage insurance?",
    "What is a prepayment penalty?",
]
OUT_OF_DOC = [
    "What is the best stock to buy right now?",
    "Who is the CEO of United Wholesale Mortgage?",
]

REFUSAL = "couldn't find"
lines = ["# Evaluation Results\n",
         "| # | Question | Pages used | Answer | Correct? |",
         "|---|---|---|---|---|"]
refusals_ok = 0

for i, q in enumerate(IN_DOC + OUT_OF_DOC, start=1):
    text, results = answer(q)
    pages = sorted({c["page"] for _, c in results})
    short = text.replace("\n", " ")[:200]

    if q in OUT_OF_DOC:
        ok = REFUSAL in text.lower()
        refusals_ok += ok
        grade = "✅ refused" if ok else "❌ made something up"
    else:
        grade = "?"          # you grade these by reading them

    lines.append(f"| {i} | {q} | {pages} | {short} | {grade} |")
    print(f"\n{i}. {q}\n   Pages: {pages}\n   {short}\n   {grade}")
    time.sleep(2)            # be gentle with the free tier

lines.append(f"\nOut-of-document questions correctly refused: {refusals_ok}/{len(OUT_OF_DOC)}")
with open("eval_results.md", "w") as f:
    f.write("\n".join(lines))
print(f"\nRefused correctly: {refusals_ok}/{len(OUT_OF_DOC)}")
print("Saved to eval_results.md")
