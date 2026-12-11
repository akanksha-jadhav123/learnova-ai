from app.services.rag_service import answer_question
from app.services.vector_store import get_or_create_collection

def search_notes_tool(query: str) -> str:
    """Searches the uploaded study materials and returns a summary."""
    try:
        # We reuse our existing RAG service
        result = answer_question(query)
        return f"Answer: {result['answer']}\nCitations: {result['citations']}"
    except Exception as e:
        return f"Error searching notes: {str(e)}"

def analyze_marks_tool(query: str) -> str:
    """Mock function for analyzing marks (we will build the real one later)."""
    return "The student's average marks are 85%. They are strongest in Math and weakest in History."

# Map of available tools
TOOLS = {
    "search_notes": search_notes_tool,
    "analyze_marks": analyze_marks_tool
}