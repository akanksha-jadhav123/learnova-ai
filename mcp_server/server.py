from mcp.server.mcpserver import MCPServer
import chromadb
from chromadb.utils import embedding_functions

# Create an MCP server (FastMCP ki jagah MCPServer use karein)
mcp = MCPServer("LearnovaStudyTools")

# Initialize ChromaDB client (connects to the Docker container running on port 8001)
chroma_client = chromadb.HttpClient(host="localhost", port=8001)
sentence_transformer_ef = embedding_functions.SentenceTransformerEmbeddingFunction(
    model_name="all-MiniLM-L6-v2"
)

@mcp.tool()
def search_notes(query: str) -> str:
    """Search the student's uploaded study materials and return relevant excerpts."""
    try:
        collection = chroma_client.get_collection(
            name="study_materials",
            embedding_function=sentence_transformer_ef
        )
        
        results = collection.query(
            query_texts=[query],
            n_results=3
        )
        
        if not results['documents'] or not results['documents'][0]:
            return "No relevant information found in the study materials."
            
        # Format the results
        formatted_results = []
        for doc, meta in zip(results['documents'][0], results['metadatas'][0]):
            page = meta.get("page", "Unknown")
            filename = meta.get("filename", "Unknown")
            formatted_results.append(f"File: {filename} (Page {page})\nExcerpt: {doc}")
            
        return "\n\n---\n\n".join(formatted_results)
        
    except Exception as e:
        return f"Error searching notes: {str(e)}"

if __name__ == "__main__":
    # Run the server using stdio transport (standard for MCP clients)
    mcp.run()