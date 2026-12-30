
import os
import uuid
import streamlit as st

from src.rag_pipeline import ingest_pdf, ask_question


# Page configuration
st.set_page_config(
    page_title="Yugdeep AI - PDF Chatbot",
    page_icon="📚",
    layout="wide"
)


# Session state
if "documents" not in st.session_state:
    st.session_state.documents = {}

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []


# Application title
st.title("📚 Yugdeep AI - PDF Chatbot")
st.caption("Upload your documents and ask questions using Generative AI.")


# Sidebar: PDF upload
with st.sidebar:
    st.header("Document Management")

    uploaded_file = st.file_uploader(
        "Upload your PDF",
        type=["pdf"]
    )

    if st.button(
        "Process PDF",
        disabled=uploaded_file is None,
        use_container_width=True
    ):
        os.makedirs("data/uploads", exist_ok=True)

        document_id = str(uuid.uuid4())

        file_path = os.path.join(
            "data/uploads",
            f"{document_id}.pdf"
        )

        try:
            with open(file_path, "wb") as file:
                file.write(uploaded_file.getvalue())

            with st.spinner(
                "Reading PDF and generating embeddings..."
            ):
                total_chunks = ingest_pdf(
                    file_path,
                    document_id
                )

            st.session_state.documents[document_id] = uploaded_file.name
            st.session_state.chat_history = []

            st.success("PDF processed successfully!")
            st.write("Total chunks:", total_chunks)

        except Exception as error:
            if os.path.exists(file_path):
                os.remove(file_path)

            st.error(f"Processing failed: {error}")


# Main chat interface
if st.session_state.documents:

    st.divider()

    selected_document = st.selectbox(
        "Select your document",
        options=list(st.session_state.documents.keys()),
        format_func=lambda doc_id: st.session_state.documents[doc_id]
    )

    if st.button("Clear chat history"):
        st.session_state.chat_history = []

    st.subheader("Chat with your PDF")

    # Display previous messages
    for message in st.session_state.chat_history:

        with st.chat_message(message["role"]):
            st.markdown(message["content"])

            if message.get("sources"):
                with st.expander("View PDF sources"):
                    for source in message["sources"]:
                        st.write(
                            f"📄 {source['file']} — Page {source['page']}"
                        )

    # User question
    question = st.chat_input(
        "Ask something about your PDF..."
    )

    if question:

        st.session_state.chat_history.append({
            "role": "user",
            "content": question
        })

        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant"):

            with st.spinner("Searching your PDF..."):

                try:
                    result = ask_question(
    question=question,
    document_id=selected_document,
    chat_history=st.session_state.chat_history[:-1]
)

                    answer = result["answer"]

                    st.markdown(answer)

                    if result["sources"]:
                        with st.expander("View PDF sources"):
                            for source in result["sources"]:
                                st.write(
                                    f"📄 {source['file']} — Page {source['page']}"
                                )

                    st.session_state.chat_history.append({
                        "role": "assistant",
                        "content": answer,
                        "sources": result["sources"]
                    })

                except Exception as error:
                    st.error(f"Something went wrong: {error}")

else:
    st.info("Please upload and process a PDF document to start chatting.")
