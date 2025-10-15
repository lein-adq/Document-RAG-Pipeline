from sentence_transformers import SentenceTransformer
from ...ports.services.embedding_service import EmbeddingService


class SentenceTransformerService(EmbeddingService):
    """
    Sentence Transformers embedding service implementation.

    Uses the sentence-transformers library to generate embeddings locally
    without requiring external API calls.

    This is a production-ready implementation using real models.
    """

    def __init__(self, model: str = "all-MiniLM-L6-v2"):
        """
        Initialize the Sentence Transformer service.

        Args:
            model: The sentence-transformers model to use
                   'all-MiniLM-L6-v2': 384 dimensions (fast, good quality)
                   'all-mpnet-base-v2': 768 dimensions (slower, better quality)
                   'paraphrase-multilingual-MiniLM-L12-v2': 384 dimensions (multilingual)
        """
        self._model_name = model
        self._model = SentenceTransformer(model)
        self._dimension = self._model.get_sentence_embedding_dimension()

    async def generate_embedding(self, text: str) -> list[float]:
        """
        Generate an embedding vector using sentence-transformers.

        Args:
            text: The text to embed

        Returns:
            A normalized embedding vector as a list of floats
        """
        # Generate embedding (returns numpy array)
        # normalize=True ensures the vector is already normalized
        vector = self._model.encode(text, normalize_embeddings=True)

        # Convert numpy array to Python list
        return vector.tolist()

    def get_dimension(self) -> int:
        """Get the embedding dimension."""
        return self._dimension

    def get_model_name(self) -> str:
        """Get the model name."""
        return self._model_name
