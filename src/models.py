from pydantic import BaseModel


# Request/Response models
class DocumentUploadRequest(BaseModel):
    """Request model for document upload."""

    name: str
    description: str
    content: str
    file_type: str = "text"


class DocumentUploadResponse(BaseModel):
    """Response model for document upload."""

    document_id: str
    total_chunks: int
    message: str


class SearchRequest(BaseModel):
    """Request model for similarity search."""

    query: str
    limit: int = 10


class SearchResult(BaseModel):
    """Individual search result."""

    chunk_content: str
    document_id: str
    position: int
    similarity_score: float


class SearchResponse(BaseModel):
    """Response model for similarity search."""

    results: list[SearchResult]
    total_results: int
