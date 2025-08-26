from langchain_community.embeddings import HuggingFaceEmbeddings
from app.core.config import settings

def get_embedding_model(use_openai=False):
    """Get embedding model for other parts of the application if needed"""
    if use_openai and settings.OPENAI_API_KEY:
        from langchain_openai import OpenAIEmbeddings
        return OpenAIEmbeddings(
            model="text-embedding-3-small",
            openai_api_key=settings.OPENAI_API_KEY
        )
    else:
        return HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2",
            model_kwargs={"device": "cpu"}
        )