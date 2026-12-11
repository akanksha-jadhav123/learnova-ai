from google import genai
from app.core.config import settings
from app.services.vector_store import get_or_create_collection

# Initialize the new Google GenAI Client
if settings.GEMINI_API_KEY:
    client = genai.Client(api_key=settings.GEMINI_API_KEY)
else:
    client = None

def answer_question(query: str, document_id: str = None):
    if not client:
        raise ValueError("Gemini API key is not configured.")
        
    collection = get_or_create_collection()
    
    # 1. Search ChromaDB
    where_filter = {"document_id": document_id} if document_id else None
    
    results = collection.query(
        query_texts=[query],
        n_results=3,
        where=where_filter
    )
    
    if not results['documents'] or not results['documents'][0]:
        return {"answer": "I couldn't find any relevant information in the uploaded documents.", "citations": []}

    # 2. Extract Context and Citations
    retrieved_chunks = results['documents'][0]
    metadatas = results['metadatas'][0]
    
    context_text = "\n\n---\n\n".join(retrieved_chunks)
    
    citations = []
    for meta in metadatas:
        citation = {
            "filename": meta.get("filename", "Unknown"),
            "page": meta.get("page", "Unknown")
        }
        if citation not in citations:
            citations.append(citation)

    # 3. Generate Answer with Gemini
    prompt = f"""
    You are a helpful study assistant. Answer the user's question using ONLY the provided context. 
    If the answer is not in the context, say "I don't know based on the provided documents."
    
    Context:
    {context_text}
    
    Question: {query}
    """
    
    # Use the new Client syntax
    response = client.models.generate_content(
        model='gemini-1.5-flash',
        contents=prompt
    )
    
    return {
        "answer": response.text,
        "citations": citations
    }