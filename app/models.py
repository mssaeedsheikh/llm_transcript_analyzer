from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class TranscriptUpload(BaseModel):
    title: str
    user_id: str

class TranscriptResponse(BaseModel):
    id: str
    title: str
    user_id: str
    created_at: datetime

class QueryRequest(BaseModel):
    transcript_id: str
    query: str
    user_id: str

class Timestamp(BaseModel):
    start: str
    end: str

class QueryResponse(BaseModel):
    answer: str
    timestamps: List[Timestamp]
    source_chunks: List[str]

class QueryHistoryItem(BaseModel):
    id: str
    transcript_id: str
    query: str
    response: QueryResponse
    created_at: datetime