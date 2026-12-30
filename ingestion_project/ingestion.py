
import hashlib
from pathlib import Path

from src.config import DOCUMENT_FOLDER
from src.document_loader import load_pdf, split_documents
from src.vector_database import get_vector_store


def calculate_file_hash(file_path):
    """Generate a unique hash for each PDF file."""
    sha256 = hashlib.sha256()

    with open(file_path, "rb") as file:
        for block in iter(lambda: file.read(4096), b""):
            sha256.update(block)

    return sha256.hexdigest()


def ingest_document(file_path, vector_store):
    """Process one PDF and store its chunks in ChromaDB."""

    file_hash = calculate_file_hash(file_path)
    file_name = Path(file_path).name

    # Check whether this PDF has already been processed
    existing = vector_store.get(
        where={"file_hash": file_hash},
        limit=1
    )

    if existing["ids"]:
        print(f"Already processed: {file_name}")
        return 0

    print(f"\nProcessing: {file_name}")

    # Load and split PDF
    documents = load_pdf(str(file_path))
    chunks = split_documents(documents)

    if not chunks:
        print(f"No readable content found: {file_name}")
        return 0

    # Add metadata to every chunk
    for chunk in chunks:
        chunk.metadata["file_hash"] = file_hash
        chunk.metadata["source"] = file_name

    # Store chunks in ChromaDB
    vector_store.add_documents(documents=chunks)

    print(f"Successfully stored {len(chunks)} chunks.")

    return len(chunks)


def main():
    """Find and process all PDFs in the documents folder."""

    document_folder = Path(DOCUMENT_FOLDER)
    document_folder.mkdir(parents=True, exist_ok=True)

    pdf_files = [
        file for file in document_folder.iterdir()
        if file.is_file() and file.suffix.lower() == ".pdf"
    ]

    if not pdf_files:
        print("No PDF files found in data/documents/")
        return

    vector_store = get_vector_store()

    total_chunks = 0

    print("\n========== DOCUMENT INGESTION STARTED ==========")

    for pdf_file in pdf_files:
        try:
            total_chunks += ingest_document(pdf_file, vector_store)
        except Exception as error:
            print(f"Error processing {pdf_file.name}: {error}")

    print("\n========== INGESTION COMPLETED ==========")
    print(f"Total PDFs found: {len(pdf_files)}")
    print(f"Total new chunks stored: {total_chunks}")


if __name__ == "__main__":
    main()
