"""API version 1."""

from fastapi import APIRouter
from .routers import documents, search, health

# Create main v1 router
api_router = APIRouter(prefix="/api/v1")

# Include all sub-routers
api_router.include_router(health.router, tags=["health"])
api_router.include_router(documents.router, tags=["documents"])
api_router.include_router(search.router, tags=["search"])

__all__ = ["api_router"]
