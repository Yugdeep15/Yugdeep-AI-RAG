
from functools import lru_cache

from langchain_chroma import Chroma

from src.config import CHROMA_PATH, COLLECTION_NAME
from src.embeddings import get_embedding_model


@lru_cache(maxsize=1)
def get_vector_store():

    embeddings = get_embedding_model()

    vector_store = Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=embeddings,
        persist_directory=CHROMA_PATH
    )

    return vector_store
