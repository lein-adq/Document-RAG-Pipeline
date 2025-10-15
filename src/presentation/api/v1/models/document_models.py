"""Document-related request/response models."""

from pydantic import BaseModel, Field


class DocumentUploadRequest(BaseModel):
    """Request model for document upload."""

    name: str = Field(
        ..., description="Document name/title", min_length=1, max_length=255
    )
    description: str = Field(..., description="Brief description of the document")
    content: str = Field(..., description="Full text content", min_length=1)
    file_type: str = Field(
        default="text", description="File type (text, pdf, docx, etc.)"
    )


class DocumentFileUploadRequest(BaseModel):
    """Request model for file upload via multipart/form-data."""

    name: str = Field(
        ..., description="Document name/title", min_length=1, max_length=255
    )
    description: str = Field(..., description="Brief description of the document")


class DocumentUploadResponse(BaseModel):
    """Response model for document upload."""

    document_id: str = Field(..., description="UUID of the created document")
    total_chunks: int = Field(..., description="Number of chunks created")
    message: str = Field(..., description="Success message")


class DocumentResponse(BaseModel):
    """Response model for document retrieval."""

    id: str = Field(..., description="Document UUID")
    name: str = Field(..., description="Document name")
    description: str = Field(..., description="Document description")
    file_type: str = Field(..., description="File type")
    upload_date: str = Field(..., description="Upload timestamp (ISO format)")
    total_chunks: int = Field(..., description="Number of chunks")
