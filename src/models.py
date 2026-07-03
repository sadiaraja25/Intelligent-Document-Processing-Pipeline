from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from enum import Enum
from datetime import datetime
from sqlalchemy import Column, String, Integer, Float, Text, Boolean, DateTime
from sqlalchemy.ext.declarative import declarative_base
import json

Base = declarative_base()

class DocumentType(str, Enum):
    LEASE = "lease"
    APPLICATION = "application"
    INVOICE = "invoice"
    INSPECTION = "inspection"
    UNKNOWN = "unknown"

class ExtractedEntity(BaseModel):
    entity_type: str = Field(description="Type: person, company, address, date, amount")
    entity_value: str = Field(description="The extracted value")
    confidence: float = Field(ge=0.0, le=1.0, description="Confidence score 0-1")
    context: Optional[str] = Field(default=None, description="Context around the entity")

class ExtractedDocument(BaseModel):
    document_type: DocumentType = Field(default=DocumentType.UNKNOWN)
    summary: str = Field(default="", description="Brief summary of the document")
    key_entities: List[ExtractedEntity] = Field(default_factory=list)
    key_dates: List[str] = Field(default_factory=list)
    key_amounts: List[float] = Field(default_factory=list)
    key_terms: List[str] = Field(default_factory=list)
    action_items: List[str] = Field(default_factory=list)
    full_validation: bool = Field(default=False)
    validation_notes: List[str] = Field(default_factory=list)

class DocumentDB(Base):
    __tablename__ = 'documents'
    
    id = Column(String(36), primary_key=True)
    filename = Column(String(255), nullable=False)
    file_size = Column(Integer)
    document_type = Column(String(50))
    summary = Column(Text)
    entities = Column(Text)
    dates = Column(Text)
    amounts = Column(Text)
    actions = Column(Text)
    validated = Column(Boolean, default=False)
    validation_notes = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    processed_at = Column(DateTime)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "filename": self.filename,
            "file_size": self.file_size,
            "document_type": self.document_type,
            "summary": self.summary,
            "entities": json.loads(self.entities) if self.entities else [],
            "dates": json.loads(self.dates) if self.dates else [],
            "amounts": json.loads(self.amounts) if self.amounts else [],
            "actions": json.loads(self.actions) if self.actions else [],
            "validated": self.validated,
            "validation_notes": self.validation_notes,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "processed_at": self.processed_at.isoformat() if self.processed_at else None
        }

class UploadResponse(BaseModel):
    id: str
    filename: str
    document_type: str
    summary: str
    status: str = "processed"
    message: Optional[str] = None

class ErrorResponse(BaseModel):
    status: str = "error"
    detail: str
    code: Optional[int] = None
