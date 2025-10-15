"""Mapper for converting between Document domain entities and DTOs."""

from .....domain.entities.document import Document
from ..models.document_models import DocumentResponse


class DocumentMapper:
    """Maps between Document domain entities and presentation DTOs."""

    @staticmethod
    def to_response(document: Document) -> DocumentResponse:
        """
        Convert a Document domain entity to a DocumentResponse DTO.

        Args:
            document: Domain entity

        Returns:
            DocumentResponse DTO for API response
        """
        return DocumentResponse(
            id=str(document.id),
            name=document.name,
            description=document.description,
            file_type=document.file_type,
            upload_date=document.upload_date.isoformat(),
            total_chunks=document.total_chunks,
        )
