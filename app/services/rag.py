from langchain.prompts import PromptTemplate
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_core.messages import HumanMessage
from app.services.vector_store import search_similar_chunks
from app.core.config import settings


def get_llm():
    """Return a ChatOpenAI LLM instance"""
    return ChatOpenAI(
        model_name="gpt-3.5-turbo",  # or gpt-4
        temperature=0,
        openai_api_key=settings.OPENAI_API_KEY
    )


def query_transcript(transcript_id: str, user_id: str, question: str):
    """Query a transcript using RAG"""
    results = search_similar_chunks(transcript_id, user_id, question)

    if not results or not results.get("documents") or not results["documents"][0]:
        return {
            "answer": "No relevant information found in the transcript.",
            "timestamps": [],
            "source_chunks": []
        }

    # Build context
    context = "\n\n".join(results["documents"][0])

    # Init LLM
    llm = get_llm()

    # Prompt
    prompt_template = PromptTemplate(
        template="""You are an assistant helping answer questions based only on transcript segments. 
Always include the relevant timestamps in your answer if they exist. 

Transcript segments:
{context}

Question: {question}

Answer:""",
        input_variables=["context", "question"],
    )
    prompt = prompt_template.format(context=context, question=question)

    try:
        result = llm.invoke([HumanMessage(content=prompt)])
        answer = result.content
    except Exception as e:
        print(f"LLM call failed: {e}")
        answer = f"Based on the transcript: {context[:500]}..." if len(context) > 500 else context

    # Extract timestamps from metadata
    timestamps = []
    if results.get("metadatas") and results["metadatas"][0]:
        for metadata in results["metadatas"][0]:
            if "start" in metadata and "end" in metadata:
                timestamps.append({
                    "start": metadata.get("start", ""),
                    "end": metadata.get("end", "")
                })

    return {
        "answer": answer,
        "timestamps": timestamps,
        "source_chunks": results["documents"][0]
    }
