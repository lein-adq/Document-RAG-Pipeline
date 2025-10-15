from uuid import UUID
from ...ports.services.chunking_service import ChunkingService
from ...domain.entities.document_chunk import DocumentChunk


class TokenChunkingService(ChunkingService):
    """
    Chunks text based on approximate token count.

    This implementation uses a simple word-based approximation where
    roughly 1 token ≈ 0.75 words (common for English text).
    For production use, consider using tiktoken for accurate token counting.
    """

    def __init__(self, chunk_size: int = 500, overlap: int = 50):
        """
        Initialize the chunking service.

        Args:
            chunk_size: Target number of tokens per chunk (default: 500)
            overlap: Number of tokens to overlap between chunks (default: 50)
        """
        self._chunk_size = chunk_size
        self._overlap = overlap

    def chunk_text(self, text: str, document_id: UUID) -> list[DocumentChunk]:
        """
        Split text into chunks of approximately chunk_size tokens.

        Uses a simple word-based approximation: ~0.75 words per token.
        Chunks overlap to preserve context across boundaries.

        Args:
            text: The full text content to chunk
            document_id: The UUID of the parent document

        Returns:
            A list of DocumentChunk objects
        """
        # Simple tokenization: split by whitespace
        words = text.split()

        # Approximate tokens using word count (1 token ≈ 0.75 words)
        words_per_chunk = int(self._chunk_size * 0.75)
        overlap_words = int(self._overlap * 0.75)

        chunks = []
        position = 0
        start_idx = 0

        while start_idx < len(words):
            # Get chunk of words
            end_idx = min(start_idx + words_per_chunk, len(words))
            chunk_words = words[start_idx:end_idx]
            chunk_text = " ".join(chunk_words)

            # Estimate token count (1 token per 0.75 words)
            token_count = int(len(chunk_words) / 0.75)

            # Create chunk entity
            chunk = DocumentChunk(
                document_id=document_id,
                content=chunk_text,
                position=position,
                token_count=token_count,
            )
            chunks.append(chunk)

            # Move to next chunk with overlap
            if end_idx >= len(words):
                break
            start_idx = end_idx - overlap_words
            position += 1

        return chunks

    def get_chunk_size(self) -> int:
        """
        Get the target chunk size in tokens.

        Returns:
            The approximate number of tokens per chunk
        """
        return self._chunk_size
