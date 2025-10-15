from abc import ABC, abstractmethod
from uuid import UUID
from ...domain.entities.document_chunk import DocumentChunk


class ChunkingService(ABC):
    """
    Abstract interface for chunking text documents.

    Large documents need to be split into smaller chunks for effective
    embedding and retrieval in RAG systems.
    """

    @abstractmethod
    def chunk_text(self, text: str, document_id: UUID) -> list[DocumentChunk]:
        """
        Split text into manageable chunks.

        Args:
            text: The full text content to chunk
            document_id: The UUID of the parent document

        Returns:
            A list of DocumentChunk objects with position and token count
        """
        pass

    @abstractmethod
    def get_chunk_size(self) -> int:
        """
        Get the target chunk size in tokens.

        Returns:
            The approximate number of tokens per chunk
        """
        pass
