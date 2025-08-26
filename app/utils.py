import re
from typing import List, Tuple
from langchain.text_splitter import RecursiveCharacterTextSplitter


def parse_transcript(content: str) -> List[Tuple[str, str]]:
    """Parse transcript with timestamps and return segments with timestamps"""
    # Regex pattern to match timestamps like [00:00:00]
    pattern = r'\[(\d{2}:\d{2}:\d{2})\](.*?)(?=\[\d{2}:\d{2}:\d{2}\]|$)'
    matches = re.findall(pattern, content, re.DOTALL)

    segments = []
    for i, (timestamp, text) in enumerate(matches):
        text = text.strip()
        if text:
            # Determine end timestamp (next segment's start or keep same if last)
            end_timestamp = timestamp
            if i < len(matches) - 1:
                end_timestamp = matches[i + 1][0]

            segments.append((f"[{timestamp}]", text, end_timestamp))

    return segments


def chunk_transcript(segments: List[Tuple[str, str, str]], chunk_size: int = 1000, chunk_overlap: int = 200) -> List[
    dict]:
    """Chunk transcript segments with timestamp awareness"""
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        length_function=len,
    )

    chunks = []
    current_chunk = []
    current_start = None
    current_end = None

    for timestamp, text, end_timestamp in segments:
        if not current_start:
            current_start = timestamp

        current_end = end_timestamp
        current_chunk.append(text)

        # Check if we should finalize this chunk
        chunk_text = " ".join(current_chunk)
        if len(chunk_text) > chunk_size:
            # Finalize the current chunk
            chunks.append({
                "text": chunk_text,
                "start": current_start,
                "end": current_end
            })

            # Start new chunk with overlap
            overlap_texts = text_splitter.split_text(chunk_text)[-1:] if chunk_overlap > 0 else []
            current_chunk = overlap_texts
            current_start = timestamp  # Reset start to current timestamp

    # Add the last chunk if any text remains
    if current_chunk:
        chunks.append({
            "text": " ".join(current_chunk),
            "start": current_start,
            "end": current_end
        })

    return chunks