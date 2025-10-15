"""Search-related request/response models."""

from pydantic import BaseModel, Field


class SearchRequest(BaseModel):
    """Request model for similarity search."""

    query: str = Field(..., description="Search query text", min_length=1)
    limit: int = Field(
        default=10, description="Maximum number of results", ge=1, le=100
    )


class SearchResult(BaseModel):
    """Individual search result."""

    chunk_content: str = Field(..., description="Content of the matching chunk")
    document_id: str = Field(..., description="UUID of the parent document")
    position: int = Field(..., description="Position of chunk in document")
    similarity_score: float = Field(..., description="Similarity score (0-1)")


class SearchResponse(BaseModel):
    """Response model for similarity search."""

    results: list[SearchResult] = Field(..., description="List of search results")
    total_results: int = Field(..., description="Total number of results returned")
