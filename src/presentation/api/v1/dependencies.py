"""FastAPI dependencies for dependency injection."""

from typing import Annotated
from fastapi import Depends, HTTPException

from ....dependencies import DependencyContainer
from ....use_cases.save_document import SaveDocumentUseCase
from ....use_cases.search_documents import SearchDocumentsUseCase
from ....ports.repositories.document_repository import DocumentRepository
from ....ports.services.embedding_service import EmbeddingService
from ....adapters.services.composite_parser_service import CompositeParserService

# This will be set by the app during startup
_container: DependencyContainer | None = None


def set_container(container: DependencyContainer):
    """Set the global dependency container."""
    global _container
    _container = container


def get_container() -> DependencyContainer:
    """Get the dependency container."""
    if _container is None:
        raise HTTPException(status_code=500, detail="Application not initialized")
    return _container


async def get_save_document_use_case(
    container: Annotated[DependencyContainer, Depends(get_container)],
) -> SaveDocumentUseCase:
    """Get the SaveDocument use case."""
    return await container.get_save_document_use_case()


async def get_search_documents_use_case(
    container: Annotated[DependencyContainer, Depends(get_container)],
) -> SearchDocumentsUseCase:
    """Get the SearchDocuments use case."""
    return await container.get_search_documents_use_case()


async def get_document_repository(
    container: Annotated[DependencyContainer, Depends(get_container)],
) -> DocumentRepository:
    """Get the document repository."""
    return await container.get_document_repository()


def get_embedding_service(
    container: Annotated[DependencyContainer, Depends(get_container)],
) -> EmbeddingService:
    """Get the embedding service."""
    return container.get_embedding_service()


def get_parser_service(
    container: Annotated[DependencyContainer, Depends(get_container)],
) -> CompositeParserService:
    """Get the document parser service."""
    return container.get_parser_service()
