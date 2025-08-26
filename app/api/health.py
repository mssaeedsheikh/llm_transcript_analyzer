from fastapi import APIRouter
from app.database import get_firestore_client
from app.services.embedding import get_embedding_model
from app.services.vector_store import chroma_client

router = APIRouter()


@router.get("")
async def health_check():
    # Test Firebase connection
    try:
        db = get_firestore_client()
        collections = list(db.collections())
        firebase_status = {
            "status": "connected",
            "collections_count": len(collections)
        }
    except Exception as e:
        firebase_status = {
            "status": "error",
            "error": str(e)
        }

    # Test Embedding connection
    try:
        embedding_model = get_embedding_model(use_openai=False)
        test_embedding = embedding_model.embed_documents(["test"])
        embedding_status = {
            "status": "connected",
            "embedding_length": len(test_embedding[0]) if test_embedding else 0
        }
    except Exception as e:
        embedding_status = {
            "status": "error",
            "error": str(e)
        }

    # Test ChromaDB connection
    try:
        collections = chroma_client.list_collections()
        chromadb_status = {
            "status": "connected",
            "collections_count": len(collections)
        }
    except Exception as e:
        chromadb_status = {
            "status": "error",
            "error": str(e)
        }

    return {
        "status": "ok",
        "services": {
            "firebase": firebase_status,
            "embedding": embedding_status,
            "chromadb": chromadb_status
        }
    }