
from langchain_groq import ChatGroq
from langchain_core.output_parsers import StrOutputParser

from src.config import GROQ_API_KEY
from src.vector_database import get_vector_store
from src.prompt_template import RAG_PROMPT


# Initialize Groq LLM
llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0,
    api_key=GROQ_API_KEY
)

# Connect prompt, LLM and output parser
rag_chain = RAG_PROMPT | llm | StrOutputParser()


def retrieve_documents(question):
    """Search relevant chunks from ChromaDB."""

    vector_store = get_vector_store()

    results = vector_store.similarity_search(
        query=question,
        k=4
    )

    return results


def generate_answer(question, documents):
    """Generate an answer using retrieved PDF context."""

    if not documents:
        return "Sorry, no relevant information found in your documents.", []

    context_parts = []
    sources = []
    seen_sources = set()

    for document in documents:
        page = document.metadata.get("page", 0) + 1
        file_name = document.metadata.get("source", "Unknown PDF")

        context_parts.append(
            f"Source: {file_name}, Page: {page}\n"
            f"{document.page_content}"
        )

        source_key = (file_name, page)

        if source_key not in seen_sources:
            sources.append({
                "file": file_name,
                "page": page
            })
            seen_sources.add(source_key)

    context = "\n\n".join(context_parts)

    answer = rag_chain.invoke({
        "context": context,
        "question": question
    })

    return answer, sources


def main():
    """Run terminal-based document retrieval chatbot."""

    print("\n====================================")
    print("       YUGDEEP AI - RETRIEVAL")
    print("====================================")
    print("Ask questions about your stored PDFs.")
    print("Type 'exit' to close the chatbot.\n")

    while True:
        question = input("\nYour Question: ").strip()

        if question.lower() in ["exit", "quit"]:
            print("Closing Yugdeep AI. Goodbye!")
            break

        if not question:
            print("Please enter a question.")
            continue

        try:
            print("\nSearching documents...")

            documents = retrieve_documents(question)

            print(f"Retrieved {len(documents)} relevant chunks.")

            answer, sources = generate_answer(question, documents)

            print("\n========== AI ANSWER ==========")
            print(answer)

            print("\n========== SOURCES ==========")

            for source in sources:
                print(
                    f"PDF: {source['file']} | Page: {source['page']}"
                )

            print("==============================")

        except Exception as error:
            print(f"\nError: {error}")


if __name__ == "__main__":
    main()
