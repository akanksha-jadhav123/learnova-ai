from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
import shutil
import os
import uuid
from sqlalchemy.orm import Session

from app.services.pdf_parser import extract_text_from_pdf
from app.services.chunker import chunk_text
from app.services.vector_store import store_chunks_in_vector_db
from app.core.database import get_db
from app.models import Document, User
from app.api.auth import get_current_user

router = APIRouter()

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.post("/upload")
async def upload_pdf(
    file: UploadFile = File(...), 
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # 1. Validate file type
    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported right now.")
    
    # 2. Save file to local storage
    document_id = str(uuid.uuid4())
    file_path = os.path.join(UPLOAD_DIR, f"{document_id}_{file.filename}")
    
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    try:
        # 3. Extract Text (Page by Page)
        pages_data = extract_text_from_pdf(file_path)
        
        # 4. Chunk Text
        chunks = chunk_text(pages_data)
        
        # 5. Store in Vector DB
        num_chunks = store_chunks_in_vector_db(chunks, document_id, file.filename)
        
        # 6. Save metadata to PostgreSQL WITH the current user's ID
        new_doc = Document(
            id=document_id,
            user_id=current_user.id, # Linked to the logged-in user
            filename=file.filename,
            file_type="pdf",
            storage_path=file_path,
            page_count=len(pages_data),
            status="indexed"
        )
        db.add(new_doc)
        db.commit()
        db.refresh(new_doc)
        
        return {
            "message": "File processed and saved to database successfully",
            "document_id": document_id,
            "filename": file.filename,
            "pages_extracted": len(pages_data),
            "chunks_stored": num_chunks
        }
        
    except Exception as e:
        db.rollback() # Undo database changes if something fails
        raise HTTPException(status_code=500, detail=str(e))