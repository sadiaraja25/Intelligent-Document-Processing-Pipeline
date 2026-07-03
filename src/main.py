import os
import logging
from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

from .routes import router
from .database import DatabaseManager

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Document Processing Pipeline",
    description="AI-powered document processing with extraction and validation",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)

@app.get("/")
async def root():
    return {
        "service": "Document Processing Pipeline",
        "version": "1.0.0",
        "endpoints": {
            "/upload": "POST - Upload and process a document",
            "/documents": "GET - List all documents",
            "/documents/{id}": "GET - Get document by ID",
            "/documents/{id}": "DELETE - Delete document",
            "/stats": "GET - Get processing statistics",
            "/docs": "GET - API documentation"
        }
    }

@app.get("/health")
async def health_check():
    try:
        db = DatabaseManager()
        with db.get_session():
            pass
        return {"status": "healthy", "database": "connected"}
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return {"status": "unhealthy", "database": "disconnected"}

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    uvicorn.run(
        "src.main:app",
        host="0.0.0.0",
        port=port,
        reload=True
    )
