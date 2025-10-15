"""
Dependency injection container for the RAG pipeline.

This module handles the creation and wiring of all application components,
following the dependency inversion principle of hexagonal architecture.
"""

from psycopg_pool import AsyncConnectionPool
from .config import AppConfig, EmbeddingProvider
from .ports.repositories.document_repository import DocumentRepository
from .ports.services.embedding_service import EmbeddingService
from .ports.services.chunking_service import ChunkingService
from .adapters.repositories.postgres_document_repository import (
    PostgresDocumentRepository,
)
from .adapters.services.token_chunking_service import TokenChunkingService
from .adapters.services.openai_embedding_service import OpenAIEmbeddingService
from .adapters.services.sentence_transformer_service import SentenceTransformerService
from .adapters.services.pdf_parser_service import PDFParserService
from .adapters.services.text_parser_service import PlainTextParserService
from .adapters.services.composite_parser_service import CompositeParserService
from .use_cases.save_document import SaveDocumentUseCase
from .use_cases.search_documents import SearchDocumentsUseCase


class DependencyContainer:
    """
    Container for managing application dependencies.

    This centralizes the creation and lifecycle of services,
    making it easy to swap implementations and manage configuration.
    """

    def __init__(self, config: AppConfig):
        """
        Initialize the container with configuration.

        Args:
            config: Application configuration
        """
        self.config = config
        self._connection_pool: AsyncConnectionPool | None = None

    async def get_connection_pool(self) -> AsyncConnectionPool:
        """
        Get or create the database connection pool.

        Returns:
            AsyncConnectionPool for database connections
        """
        if self._connection_pool is None:
            self._connection_pool = AsyncConnectionPool(
                conninfo=self.config.database.get_connection_string(),
                min_size=self.config.database.min_connections,
                max_size=self.config.database.max_connections,
                open=False,
            )
            await self._connection_pool.open()
            await self._connection_pool.wait()
        return self._connection_pool

    async def close(self):
        """Close the connection pool and cleanup resources."""
        if self._connection_pool:
            await self._connection_pool.close()
            self._connection_pool = None

    async def get_document_repository(self) -> DocumentRepository:
        """
        Create the document repository.

        Returns:
            DocumentRepository implementation
        """
        pool = await self.get_connection_pool()
        return PostgresDocumentRepository(pool)

    def get_chunking_service(self) -> ChunkingService:
        """
        Create the chunking service.

        Returns:
            ChunkingService implementation
        """
        return TokenChunkingService(
            chunk_size=self.config.chunking.chunk_size,
            overlap=self.config.chunking.overlap,
        )

    def get_parser_service(self) -> CompositeParserService:
        """
        Create the document parser service.

        Returns:
            CompositeParserService with all available parsers
        """
        return CompositeParserService(
            parsers=[
                PDFParserService(),
                PlainTextParserService(),
                # Add more parsers here as needed:
                # DOCXParserService(),
                # HTMLParserService(),
            ]
        )

    def get_embedding_service(self) -> EmbeddingService:
        """
        Create the embedding service based on configuration.

        Returns:
            EmbeddingService implementation

        Raises:
            ValueError: If provider is unknown
        """
        if self.config.embedding.provider == EmbeddingProvider.OPENAI:
            return OpenAIEmbeddingService(model=self.config.embedding.model)
        elif self.config.embedding.provider == EmbeddingProvider.SENTENCE_TRANSFORMER:
            return SentenceTransformerService(model=self.config.embedding.model)
        else:
            raise ValueError(
                f"Unknown embedding provider: {self.config.embedding.provider}"
            )

    async def get_save_document_use_case(self) -> SaveDocumentUseCase:
        """
        Create the SaveDocument use case with all dependencies.

        Returns:
            SaveDocumentUseCase instance
        """
        return SaveDocumentUseCase(
            repository=await self.get_document_repository(),
            chunking_service=self.get_chunking_service(),
            embedding_service=self.get_embedding_service(),
        )

    async def get_search_documents_use_case(self) -> SearchDocumentsUseCase:
        """
        Create the SearchDocuments use case with all dependencies.

        Returns:
            SearchDocumentsUseCase instance
        """
        return SearchDocumentsUseCase(
            repository=await self.get_document_repository(),
            embedding_service=self.get_embedding_service(),
        )
