import os
import logging
from typing import Optional
from dotenv import load_dotenv

from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate

from .models import ExtractedDocument

load_dotenv()
logger = logging.getLogger(__name__)

class DocumentExtractor:
    def __init__(self, model: str = "llama-3.3-70b-versatile", temperature: float = 0.1):
        self.api_key = os.getenv("GROQ_API_KEY")
        if not self.api_key:
            raise ValueError("GROQ_API_KEY not found")
        
        self.llm = ChatGroq(
            model=model,
            temperature=temperature,
            api_key=self.api_key
        )
        self.structured_llm = self.llm.with_structured_output(ExtractedDocument)
    
    def process_document(self, text: str, filename: str = "") -> Optional[ExtractedDocument]:
        try:
            if len(text) > 8000:
                text = text[:8000] + "... [truncated]"
            
            prompt = ChatPromptTemplate.from_messages([
                ("system", """You are a document analysis expert. Extract structured information.
                Analyze and extract: document type, summary, key entities, dates, amounts, action items, validation status.
                Use empty strings or lists if information is not found."""),
                ("human", "Analyze this document:\n\nFilename: {filename}\n\nContent:\n{text}")
            ])
            
            result = self.structured_llm.invoke({
                "filename": filename,
                "text": text
            })
            return result
        except Exception as e:
            logger.error(f"Document processing failed: {e}")
            return None
