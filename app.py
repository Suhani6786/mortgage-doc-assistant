import streamlit as st
from rag import answer

st.set_page_config(page_title="Mortgage Doc Assistant", page_icon="🏠")
st.title("🏠 Mortgage Doc Assistant")
st.caption("Answers come only from the CFPB *Your Home Loan Toolkit*, with page citations.")
st.info("Demo only: please do not enter personal or financial information.")

# ---------- Sidebar ----------
EXAMPLES = [
    "What is escrow?",
    "How much should I put down on a house?",
    "What are closing costs?",
    "What happens if I can't pay my mortgage?",
]
clicked = None
with st.sidebar:
    st.header("About")
    st.write("A RAG chatbot: it searches the document by meaning, "
             "then Gemini answers using only the matching pages.")
    st.subheader("Try asking")
    for ex in EXAMPLES:
        if st.button(ex):
            clicked = ex
    if st.button("🗑️ Clear chat"):
        st.session_state.messages = []

# ---------- Chat memory ----------
if "messages" not in st.session_state:
    st.session_state.messages = []


def show_sources(sources):
    with st.expander("📄 Sources"):
        for s in sources:
            st.markdown(f"**Page {s['page']}** · match {s['score']:.2f}")
            st.caption(s["text"][:300] + "...")


# Show past messages
for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])
        if m.get("sources"):
            show_sources(m["sources"])

# ---------- New question ----------
typed = st.chat_input("Ask about home loans...")
question = typed or clicked

if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        try:
            with st.spinner("Searching the document..."):
                text, results = answer(question)
            sources = [{"page": c["page"], "text": c["text"], "score": s}
                       for s, c in results]
            st.markdown(text)
            show_sources(sources)
            st.session_state.messages.append(
                {"role": "assistant", "content": text, "sources": sources})
        except Exception as e:
            st.error("Something went wrong. Please try again in a few seconds.")
            print("ERROR:", e)
