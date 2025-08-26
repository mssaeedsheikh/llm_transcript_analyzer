from fastapi import APIRouter, UploadFile, File, HTTPException, BackgroundTasks
from app.database import get_firestore_client, TRANSCRIPTS_COLLECTION
from app.models import TranscriptUpload, TranscriptResponse
from app.utils import parse_transcript, chunk_transcript
from app.services.vector_store import add_transcript_to_vector_store
import uuid
from datetime import datetime

router = APIRouter()


@router.post("/upload")
async def upload_transcript(
        background_tasks: BackgroundTasks,
        file: UploadFile = File(...),
        title: str = "Untitled",
        user_id: str = "default_user"
):
    # Validate file type
    if not file.filename.endswith('.txt'):
        raise HTTPException(status_code=400, detail="Only text files are supported")

    # Read file content
    content = (await file.read()).decode("utf-8")

    # Generate transcript ID
    transcript_id = str(uuid.uuid4())

    # Store transcript metadata in Firestore
    db = get_firestore_client()
    transcript_data = {
        "id": transcript_id,
        "title": title,
        "user_id": user_id,
        "created_at": datetime.now(),
        "original_filename": file.filename
    }

    db.collection(TRANSCRIPTS_COLLECTION).document(transcript_id).set(transcript_data)

    # Process transcript in background
    background_tasks.add_task(
        process_and_store_transcript,
        transcript_id,
        user_id,
        content
    )

    return {"id": transcript_id, "message": "Transcript uploaded and processing started"}


def process_and_store_transcript(transcript_id: str, user_id: str, content: str):
    """Process transcript and store in vector database (runs in background)"""
    try:
        # Parse transcript
        segments = parse_transcript(content)

        # Chunk transcript
        chunks = chunk_transcript(segments)

        # Store in vector database
        add_transcript_to_vector_store(transcript_id, user_id, chunks)

        # Update status in Firestore
        db = get_firestore_client()
        db.collection(TRANSCRIPTS_COLLECTION).document(transcript_id).update({
            "processed": True,
            "chunk_count": len(chunks),
            "processed_at": datetime.now()
        })

    except Exception as e:
        # Update with error status
        db = get_firestore_client()
        db.collection(TRANSCRIPTS_COLLECTION).document(transcript_id).update({
            "processed": False,
            "error": str(e)
        })


@router.get("/{user_id}")
async def get_user_transcripts(user_id: str):
    """Get all transcripts for a user"""
    db = get_firestore_client()
    transcripts_ref = db.collection(TRANSCRIPTS_COLLECTION).where("user_id", "==", user_id)
    docs = transcripts_ref.stream()

    transcripts = []
    for doc in docs:
        transcript_data = doc.to_dict()
        transcripts.append(transcript_data)

    return transcripts