
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Groq API key
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# ChromaDB settings
CHROMA_PATH = "./chroma_db"

COLLECTION_NAME = "yugdeep_ai_documents"

DOCUMENT_FOLDER = "./data/documents"

# Check API key
if not GROQ_API_KEY:
    raise ValueError(
        "GROQ_API_KEY not found. Check your .env file."
    )
