
import os
from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not GROQ_API_KEY:
    try:
        import streamlit as st
        GROQ_API_KEY = st.secrets["GROQ_API_KEY"]
    except Exception:
        pass

CHROMA_PATH = "./chroma_db"
COLLECTION_NAME = "yugdeep_ai_documents"
DOCUMENT_FOLDER = "./data/documents"

if not GROQ_API_KEY:
    raise ValueError(
        "GROQ_API_KEY not found. Check your .env file or Streamlit Secrets."
    )
