import random
from ...ports.services.embedding_service import EmbeddingService


class OpenAIEmbeddingService(EmbeddingService):
    """
    Mock/placeholder implementation of OpenAI embedding service.

    This generates random embeddings for demonstration purposes.
    In production, replace this with actual OpenAI API calls.

    Example production implementation:
        from openai import AsyncOpenAI
        client = AsyncOpenAI(api_key="your-api-key")
        response = await client.embeddings.create(
            model="text-embedding-3-small",
            input=text
        )
        return response.data[0].embedding
    """

    def __init__(self, model: str = "text-embedding-3-small"):
        """
        Initialize the OpenAI embedding service.

        Args:
            model: The OpenAI model to use
                   'text-embedding-3-small': 1536 dimensions
                   'text-embedding-3-large': 3072 dimensions
                   'text-embedding-ada-002': 1536 dimensions (legacy)
        """
        self._model = model
        self._dimension = 1536 if "small" in model or "ada" in model else 3072

    async def generate_embedding(self, text: str) -> list[float]:
        """
        Generate a mock embedding vector.

        PLACEHOLDER: Returns random normalized vector.
        Replace with actual OpenAI API call in production.

        Args:
            text: The text to embed

        Returns:
            A random normalized vector of the appropriate dimension
        """
        # Generate random vector
        vector = [random.gauss(0, 1) for _ in range(self._dimension)]

        # Normalize to unit length (cosine similarity works best with normalized vectors)
        magnitude = sum(x**2 for x in vector) ** 0.5
        normalized = [x / magnitude for x in vector]

        return normalized

    def get_dimension(self) -> int:
        """Get the embedding dimension."""
        return self._dimension

    def get_model_name(self) -> str:
        """Get the model name."""
        return self._model
