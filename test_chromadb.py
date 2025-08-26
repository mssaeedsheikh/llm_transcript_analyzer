import os
import sys
from dotenv import load_dotenv

# Add the app directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

from app.services.vector_store import chroma_client


def test_chromadb_connection():
    print("Testing ChromaDB connection...")

    try:
        # Test ChromaDB connection by listing collections
        collections = chroma_client.list_collections()
        print("✅ ChromaDB connection successful!")
        print(f"Found {len(collections)} collections")

        return True
    except Exception as e:
        print(f"❌ ChromaDB connection failed: {e}")
        return False


if __name__ == "__main__":
    test_chromadb_connection()