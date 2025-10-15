from uuid import UUID, uuid4
from dataclasses import dataclass, field


@dataclass
class DocumentEmbedding:
    """
    Represents a vector embedding for a document chunk.

    Embeddings are dense vector representations of text that enable
    semantic similarity search in the RAG pipeline.

    Attributes:
        chunk_id: Reference to the document chunk this embedding represents
        embedding: The vector representation (list of floats)
        model_name: Name of the embedding model used (e.g., 'text-embedding-3-small', 'all-MiniLM-L6-v2')
        dimension: Dimensionality of the embedding vector
        id: Unique identifier for the embedding
    """

    chunk_id: UUID
    embedding: list[float]
    model_name: str
    dimension: int
    id: UUID = field(default_factory=uuid4)
