from fastapi import APIRouter, HTTPException
from google.cloud import firestore
from google.cloud.firestore_v1 import FieldFilter

from app.database import get_firestore_client, QUERIES_COLLECTION, TRANSCRIPTS_COLLECTION
from app.models import QueryRequest, QueryResponse, QueryHistoryItem
from app.services.rag import query_transcript
import uuid
from datetime import datetime

router = APIRouter()

#### require indexing in the firebase for getting history
@router.get("/history/{user_id}/{transcript_id}")
async def get_query_history(user_id: str, transcript_id: str):
    """Get query history for a specific transcript and user"""
    db = get_firestore_client()
    queries_ref = db.collection(QUERIES_COLLECTION) \
        .where(filter=FieldFilter("user_id", "==", user_id)) \
        .where(filter=FieldFilter("transcript_id", "==", transcript_id)) \
        .order_by("created_at", direction=firestore.Query.DESCENDING)

    docs = queries_ref.stream()

    queries = []
    for doc in docs:
        query_data = doc.to_dict()
        queries.append(query_data)

    return queries

@router.post("/ask", response_model=QueryResponse)
async def ask_question(request: QueryRequest):
    # Verify user has access to this transcript
    db = get_firestore_client()
    transcript_ref = db.collection(TRANSCRIPTS_COLLECTION).document(request.transcript_id)
    transcript = transcript_ref.get()

    if not transcript.exists:
        raise HTTPException(status_code=404, detail="Transcript not found")

    transcript_data = transcript.to_dict()
    if transcript_data["user_id"] != request.user_id:
        raise HTTPException(status_code=403, detail="Access denied")

    # Check if transcript is processed
    if not transcript_data.get("processed", False):
        raise HTTPException(status_code=400, detail="Transcript is still being processed")

    # Check query history for cached response
    query_ref = db.collection(QUERIES_COLLECTION)

    cached_query = query_ref \
        .where(filter=FieldFilter("transcript_id", "==", request.transcript_id)) \
        .where(filter=FieldFilter("query", "==", request.query)) \
        .limit(1) \
        .get()

    if cached_query:
        # Return cached response
        cached_data = cached_query[0].to_dict()
        return cached_data["response"]

    # Process query with RAG
    response = query_transcript(
        request.transcript_id,
        request.user_id,
        request.query
    )

    # Store query and response in history
    query_id = str(uuid.uuid4())
    query_data = {
        "id": query_id,
        "transcript_id": request.transcript_id,
        "user_id": request.user_id,
        "query": request.query,
        "response": response,
        "created_at": datetime.now()
    }

    db.collection(QUERIES_COLLECTION).document(query_id).set(query_data)

    return response


@router.get("/history/{user_id}/{transcript_id}")
async def get_query_history(user_id: str, transcript_id: str):
    """Get query history for a specific transcript and user"""
    db = get_firestore_client()
    queries_ref = db.collection(QUERIES_COLLECTION) \
        .where("user_id", "==", user_id) \
        .where("transcript_id", "==", transcript_id) \
        .order_by("created_at", direction=firestore.Query.DESCENDING)

    docs = queries_ref.stream()

    queries = []
    for doc in docs:
        query_data = doc.to_dict()
        queries.append(query_data)

    return queries