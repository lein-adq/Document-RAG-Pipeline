"""Health check endpoints."""

from fastapi import APIRouter

router = APIRouter()


@router.get("/")
async def root():
    """Root health check endpoint."""
    return {
        "message": "RAG Document Pipeline is running",
        "version": "0.1.0",
        "status": "healthy",
    }


@router.get("/health")
async def health_check():
    """Dedicated health check endpoint."""
    return {
        "status": "healthy",
        "service": "rag-document-pipeline",
        "version": "0.1.0",
    }
