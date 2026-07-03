import os
import logging
from typing import Optional
from fastapi import APIRouter, UploadFile, File, HTTPException, Query
from fastapi.responses import JSONResponse

from .models import UploadResponse, ErrorResponse
from .parser import DocumentParser
from .extractor import DocumentExtractor
from .database import DatabaseManager

logger = logging.getLogger(__name__)

router = APIRouter()
parser = DocumentParser()
extractor = DocumentExtractor()
db = DatabaseManager()

@router.post("/upload", response_model=UploadResponse, responses={400: {"model": ErrorResponse}})
async def upload_document(file: UploadFile = File(...)):
    try:
        content = await file.read()
        
        is_valid, error = parser.validate_file(content, file.filename)
        if not is_valid:
            raise HTTPException(status_code=400, detail=error)
        
        text = parser.parse(content, file.filename)
        if not text.strip():
            raise HTTPException(status_code=400, detail="No text content found")
        
        result = extractor.process_document(text, file.filename)
        if not result:
            raise HTTPException(status_code=500, detail="Failed to extract information")
        
        doc_id = db.save_document(
            filename=file.filename,
            result=result,
            file_size=parser.get_file_size(content)
        )
        
        return UploadResponse(
            id=doc_id,
            filename=file.filename,
            document_type=result.document_type.value if result.document_type else "unknown",
            summary=result.summary[:200] + "..." if len(result.summary) > 200 else result.summary,
            status="processed"
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Upload failed: {e}")
        raise HTTPException(status_code=500, detail=f"Processing failed: {str(e)}")

@router.get("/documents/{doc_id}")
async def get_document(doc_id: str):
    doc = db.get_document(doc_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    return doc

@router.get("/documents")
async def list_documents(
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
    doc_type: Optional[str] = Query(None)
):
    if doc_type:
        return db.get_documents_by_type(doc_type)
    return db.get_documents(limit=limit, offset=offset)

@router.delete("/documents/{doc_id}")
async def delete_document(doc_id: str):
    success = db.delete_document(doc_id)
    if not success:
        raise HTTPException(status_code=404, detail="Document not found")
    return {"status": "deleted", "id": doc_id}

@router.get("/stats")
async def get_stats():
    docs = db.get_documents(limit=1000)
    return {
        "total_documents": len(docs),
        "document_types": {
            "lease": len([d for d in docs if d.get("document_type") == "lease"]),
            "application": len([d for d in docs if d.get("document_type") == "application"]),
            "invoice": len([d for d in docs if d.get("document_type") == "invoice"]),
            "inspection": len([d for d in docs if d.get("document_type") == "inspection"]),
            "unknown": len([d for d in docs if d.get("document_type") == "unknown"])
        },
        "validated": len([d for d in docs if d.get("validated")])
    }

