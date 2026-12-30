
import uuid
import os

from langchain_groq import ChatGroq
from langchain_core.output_parsers import StrOutputParser

from src.config import GROQ_API_KEY
from src.document_loader import load_pdf, split_documents
from src.vector_database import get_vector_store
from src.prompt_template import RAG_PROMPT


# Initialize Groq AI model
llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0,
    api_key=GROQ_API_KEY
)

# Connect prompt template with Groq
rag_chain = RAG_PROMPT | llm | StrOutputParser()


# Process and store PDF
def ingest_pdf(file_path, document_id):

    if not os.path.exists(file_path):
        raise FileNotFoundError("PDF file does not exist.")

    documents = load_pdf(file_path)

    if not documents:
        raise ValueError("No readable pages found in PDF.")

    chunks = split_documents(documents)

    if not chunks:
        raise ValueError("No readable text found in PDF.")

    file_name = os.path.basename(file_path)

    for chunk in chunks:
        chunk.metadata["document_id"] = document_id
        chunk.metadata["source"] = file_name

    vector_store = get_vector_store()

    ids = [str(uuid.uuid4()) for _ in chunks]

    vector_store.add_documents(
        documents=chunks,
        ids=ids
    )

    return len(chunks)


# Retrieve and answer questions
def ask_question(
    question,
    document_id,
    chat_history=None,
    page_number=None
):

    if not question.strip():
        raise ValueError("Please enter a question.")

    if not document_id:
        raise ValueError("Please select a document.")

    vector_store = get_vector_store()

    filters = {
        "document_id": {"$eq": document_id}
    }

    if page_number is not None:
        filters = {
            "$and": [
                {"document_id": {"$eq": document_id}},
                {"page": {"$eq": page_number - 1}}
            ]
        }

    results = vector_store.similarity_search(
        query=question,
        k=4,
        filter=filters
    )

    if not results:
        return {
            "answer": "Sorry, I could not find this information in your PDF.",
            "sources": []
        }

    context_parts = []
    sources = []
    seen_sources = set()

    for document in results:

        page = document.metadata.get("page", 0) + 1
        source = document.metadata.get("source", "PDF")

        context_parts.append(
            f"Source: {source}, Page: {page}\n"
            f"{document.page_content}"
        )

        source_key = (source, page)

        if source_key not in seen_sources:
            sources.append({
                "file": source,
                "page": page
            })
            seen_sources.add(source_key)

   
    context = "\n\n".join(context_parts)

    # Build conversation history
    history_text = ""

    if chat_history:
        for message in chat_history[-10:]:
            role = message["role"].capitalize()
            content = message["content"]

            history_text += f"{role}: {content}\n"

    # Generate answer
    answer = rag_chain.invoke({
        "context": context,
        "question": question,
        "chat_history": history_text
    })

    return {
        "answer": answer,
        "sources": sources
    }
