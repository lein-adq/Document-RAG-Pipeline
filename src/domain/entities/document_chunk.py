from uuid import UUID, uuid4
from dataclasses import dataclass, field


@dataclass
class DocumentChunk:
    """
    Represents a chunk of text from a larger document.

    In RAG pipelines, large documents are split into smaller chunks
    to improve retrieval accuracy and stay within token limits.

    Attributes:
        document_id: Reference to the parent document
        content: The text content of this chunk
        position: The position/order of this chunk in the document (0-indexed)
        token_count: Approximate number of tokens in this chunk
        id: Unique identifier for the chunk
    """

    document_id: UUID
    content: str
    position: int
    token_count: int
    id: UUID = field(default_factory=uuid4)
