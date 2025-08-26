import chromadb
from chromadb.utils.embedding_functions import SentenceTransformerEmbeddingFunction
import uuid

# Initialize ChromaDB client with persistent storage
chroma_client = chromadb.PersistentClient(path="./chroma_db")

# Use ChromaDB's built-in SentenceTransformer embedding function
embedding_function = SentenceTransformerEmbeddingFunction(model_name="all-MiniLM-L6-v2")


def get_or_create_collection(transcript_id: str, user_id: str):
    """Get or create a ChromaDB collection for a specific transcript"""
    collection_name = f"{user_id}_{transcript_id}"

    return chroma_client.get_or_create_collection(
        name=collection_name,
        embedding_function=embedding_function
    )


def add_transcript_to_vector_store(transcript_id: str, user_id: str, chunks: list):
    """Add transcript chunks to vector store"""
    collection = get_or_create_collection(transcript_id, user_id)

    # Generate IDs for each chunk
    ids = [str(uuid.uuid4()) for _ in chunks]

    # Extract documents and metadata
    documents = [chunk["text"] for chunk in chunks]
    metadatas = [{"start": chunk["start"], "end": chunk["end"]} for chunk in chunks]

    # Add documents to collection
    collection.add(
        documents=documents,
        metadatas=metadatas,
        ids=ids
    )

    return True


def search_similar_chunks(transcript_id: str, user_id: str, query: str, k: int = 5):
    """Search for similar chunks in the vector store"""
    collection = get_or_create_collection(transcript_id, user_id)
    results = collection.query(
        query_texts=[query],
        n_results=k
    )

    return results