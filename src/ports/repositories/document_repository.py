from abc import ABC, abstractmethod
from uuid import UUID
from ...domain.entities.document import Document
from ...domain.entities.document_chunk import DocumentChunk
from ...domain.entities.document_embedding import DocumentEmbedding


class DocumentRepository(ABC):
    """
    Abstract repository for managing documents, chunks, and embeddings.

    This interface defines the contract for persisting and retrieving
    RAG pipeline data from a database.
    """

    @abstractmethod
    async def save(
        self,
        document: Document,
        chunks: list[DocumentChunk],
        embeddings: list[DocumentEmbedding],
    ) -> UUID:
        """
        Save a document along with its chunks and embeddings.

        This operation should be atomic - either all data is saved or none.

        Args:
            document: The document entity
            chunks: List of document chunks
            embeddings: List of embeddings for the chunks

        Returns:
            The UUID of the saved document
        """
        pass

    @abstractmethod
    async def find_by_id(self, document_id: UUID) -> Document | None:
        """
        Retrieve a document by its ID.

        Args:
            document_id: The UUID of the document

        Returns:
            The Document entity or None if not found
        """
        pass

    @abstractmethod
    async def search_by_similarity(
        self, query_embedding: list[float], limit: int = 10
    ) -> list[tuple[DocumentChunk, float]]:
        """
        Search for similar document chunks using vector similarity.

        Args:
            query_embedding: The embedding vector to search with
            limit: Maximum number of results to return

        Returns:
            List of tuples containing (chunk, similarity_score)
            Sorted by similarity score in descending order
        """
        pass
