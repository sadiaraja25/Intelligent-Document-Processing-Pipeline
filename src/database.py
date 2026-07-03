import os
import json
import uuid
from datetime import datetime
from typing import Optional, List, Dict, Any
from contextlib import contextmanager

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from .models import DocumentDB, ExtractedDocument

class DatabaseManager:
    def __init__(self, database_url: Optional[str] = None):
        if not database_url:
            database_url = os.getenv("DATABASE_URL", "sqlite:///./data/documents.db")
        
        if database_url.startswith("sqlite:///"):
            db_path = database_url.replace("sqlite:///", "")
            os.makedirs(os.path.dirname(db_path) if os.path.dirname(db_path) else ".", exist_ok=True)
        
        self.engine = create_engine(database_url, connect_args={"check_same_thread": False})
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
        DocumentDB.metadata.create_all(bind=self.engine)
    
    @contextmanager
    def get_session(self):
        session = self.SessionLocal()
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()
    
    def save_document(self, filename: str, result: ExtractedDocument, file_size: int = 0) -> str:
        doc_id = str(uuid.uuid4())
        
        with self.get_session() as session:
            doc = DocumentDB(
                id=doc_id,
                filename=filename,
                file_size=file_size,
                document_type=result.document_type.value if result.document_type else "unknown",
                summary=result.summary,
                entities=json.dumps([e.model_dump() for e in result.key_entities]),
                dates=json.dumps(result.key_dates),
                amounts=json.dumps(result.key_amounts),
                actions=json.dumps(result.action_items),
                validated=result.full_validation,
                validation_notes=json.dumps(result.validation_notes),
                processed_at=datetime.utcnow()
            )
            session.add(doc)
        return doc_id
    
    def get_document(self, doc_id: str) -> Optional[Dict[str, Any]]:
        with self.get_session() as session:
            doc = session.query(DocumentDB).filter(DocumentDB.id == doc_id).first()
            return doc.to_dict() if doc else None
    
    def get_documents(self, limit: int = 100, offset: int = 0) -> List[Dict[str, Any]]:
        with self.get_session() as session:
            docs = session.query(DocumentDB).order_by(DocumentDB.created_at.desc()).limit(limit).offset(offset).all()
            return [doc.to_dict() for doc in docs]
    
    def get_documents_by_type(self, doc_type: str) -> List[Dict[str, Any]]:
        with self.get_session() as session:
            docs = session.query(DocumentDB).filter(DocumentDB.document_type == doc_type).all()
            return [doc.to_dict() for doc in docs]
    
    def delete_document(self, doc_id: str) -> bool:
        with self.get_session() as session:
            doc = session.query(DocumentDB).filter(DocumentDB.id == doc_id).first()
            if doc:
                session.delete(doc)
                return True
            return False
