import fitz  # PyMuPDF

def extract_text_from_pdf(file_path: str) -> list[dict]:
    """
    Extracts text page by page. 
    Returns a list of dictionaries: [{"page_number": 1, "text": "..."}]
    """
    doc = fitz.open(file_path)
    pages_data = []
    
    for page_num in range(len(doc)):
        page = doc.load_page(page_num)
        text = page.get_text("text")
        if text.strip(): # Only add if there is actual text
            pages_data.append({
                "page_number": page_num + 1,
                "text": text
            })
            
    doc.close()
    return pages_data