import streamlit as st
from rag import answer

st.title("🏠 Mortgage Doc Assistant")
st.write("Ask a question about home loans. Answers come from the CFPB *Your Home Loan Toolkit*.")

question = st.text_input("Your question:", placeholder="e.g. What is escrow?")

if st.button("Ask"):
    if question:
        with st.spinner("Searching the document..."):
            text, sources = answer(question)
        st.success(text)

        with st.expander("📄 Sources used"):
            for score, c in sources:
                st.markdown(f"**Page {c['page']}** · match {score:.2f}")
                st.caption(c["text"][:300] + "...")
    else:
        st.warning("Please type a question first.")
