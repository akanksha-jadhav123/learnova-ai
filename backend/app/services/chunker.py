def chunk_text(pages_data: list[dict], chunk_size: int = 500, overlap: int = 50) -> list[dict]:
    chunks = []
    
    for page in pages_data:
        text = page["text"]
        page_num = page["page_number"]
        
        for i in range(0, len(text), chunk_size - overlap):
            chunk = text[i:i + chunk_size]
            if len(chunk.strip()) > 20:
                chunks.append({
                    "text": chunk.strip(),
                    "page_number": page_num,
                    "metadata": {"page": page_num}
                })
                
    return chunks