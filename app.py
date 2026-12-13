import os
import streamlit as st
from dotenv import load_dotenv
from google import genai

# ---------- Setup ----------
load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
MODEL = "gemini-3.5-flash-lite"

# ---------- Page ----------
st.title("🏠 Mortgage Doc Assistant")
st.write("Ask a question about home loans.")

question = st.text_input("Your question:", placeholder="e.g. What is escrow?")

if st.button("Ask"):
    if question:
        with st.spinner("Thinking..."):
            response = client.models.generate_content(
                model=MODEL,
                contents="Answer simply for a first-time homebuyer: " + question
            )
        st.success(response.text)
    else:
        st.warning("Please type a question first.")
