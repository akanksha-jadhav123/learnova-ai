import chromadb
from chromadb.utils import embedding_functions
from app.core.config import settings

chroma_client = chromadb.HttpClient(host=settings.CHROMA_HOST, port=settings.CHROMA_PORT)

sentence_transformer_ef = embedding_functions.SentenceTransformerEmbeddingFunction(
    model_name=settings.EMBEDDING_MODEL
)

def get_or_create_collection():
    return chroma_client.get_or_create_collection(
        name=settings.COLLECTION_NAME,
        embedding_function=sentence_transformer_ef
    )

def store_chunks_in_vector_db(chunks: list[dict], document_id: str, filename: str):
    collection = get_or_create_collection()
    documents = [c["text"] for c in chunks]
    metadatas = [{"page": c["page_number"], "document_id": document_id, "filename": filename} for c in chunks]
    ids = [f"{document_id}_{i}" for i in range(len(chunks))]
    
    collection.add(
        documents=documents,
        metadatas=metadatas,
        ids=ids
    )
    return len(chunks)