import os
import tempfile
from pathlib import Path
from typing import Optional
import logging

import PyPDF2
import docx

logger = logging.getLogger(__name__)

class DocumentParser:
    SUPPORTED_EXTENSIONS = {'.pdf', '.docx', '.txt', '.md'}
    
    def parse(self, content: bytes, filename: str) -> str:
        ext = Path(filename).suffix.lower()
        
        if ext == '.pdf':
            return self._parse_pdf(content)
        elif ext == '.docx':
            return self._parse_docx(content)
        elif ext in ['.txt', '.md']:
            return self._parse_text(content)
        else:
            raise ValueError(f"Unsupported file type: {ext}")
    
    def _parse_pdf(self, content: bytes) -> str:
        with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp:
            tmp.write(content)
            tmp_path = tmp.name
        
        try:
            text_parts = []
            with open(tmp_path, 'rb') as f:
                reader = PyPDF2.PdfReader(f)
                for page_num, page in enumerate(reader.pages, 1):
                    try:
                        page_text = page.extract_text()
                        if page_text.strip():
                            text_parts.append(page_text)
                    except Exception as e:
                        logger.warning(f"Failed to extract text from page {page_num}: {e}")
            return '\n\n'.join(text_parts)
        finally:
            try:
                os.unlink(tmp_path)
            except:
                pass
    
    def _parse_docx(self, content: bytes) -> str:
        with tempfile.NamedTemporaryFile(delete=False, suffix='.docx') as tmp:
            tmp.write(content)
            tmp_path = tmp.name
        
        try:
            doc = docx.Document(tmp_path)
            paragraphs = []
            for para in doc.paragraphs:
                if para.text.strip():
                    paragraphs.append(para.text)
            return '\n\n'.join(paragraphs)
        finally:
            try:
                os.unlink(tmp_path)
            except:
                pass
    
    def _parse_text(self, content: bytes) -> str:
        try:
            return content.decode('utf-8')
        except UnicodeDecodeError:
            return content.decode('latin-1')
    
    def get_file_size(self, content: bytes) -> int:
        return len(content)
    
    def validate_file(self, content: bytes, filename: str) -> tuple[bool, Optional[str]]:
        ext = Path(filename).suffix.lower()
        if ext not in self.SUPPORTED_EXTENSIONS:
            return False, f"Unsupported file type: {ext}"
        if len(content) > 10 * 1024 * 1024:
            return False, "File too large (max 10MB)"
        if len(content) == 0:
            return False, "File is empty"
        return True, None
