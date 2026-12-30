# Yugdeep AI – PDF RAG Chatbot

An AI-powered PDF chatbot built using Retrieval-Augmented Generation (RAG)

## Features
- Upload PDF documents through Streamlit.
- Extract and split PDF content into chunks.
- Generate embeddings using Hugging Face.
- Store and retrieve document vectors using ChromaDB.
- Generate context-based answers using Groq LLM.
- Display relevant PDF source pages.

## Tech Stack
- Python
- LangChain
- Groq
- Hugging Face
- ChromaDB
- Streamlit

## Project Structure
- `ingestion_project/` – Document ingestion
- `retrieval_project/` – Document retrieval
- `src/` – Shared modules
- `app.py` – Streamlit application
- `requirements.txt` – Dependencies

## Installation

```bash
git clone https://github.com/Yugdeep15/Yugdeep-AI-RAG.git
cd Yugdeep-AI-RAG

conda create -n yugdeep-rag python=3.11
conda activate yugdeep-rag

pip install -r requirements.txt
```

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key
```

## Run Application

```bash
streamlit run app.py
```

## Author
Yugdeep
