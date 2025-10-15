from abc import ABC, abstractmethod


class EmbeddingService(ABC):
    """
    Abstract interface for generating text embeddings.

    This allows the application to work with different embedding providers
    (OpenAI, Sentence Transformers, Cohere, etc.) without coupling to a specific implementation.
    """

    @abstractmethod
    async def generate_embedding(self, text: str) -> list[float]:
        """
        Generate a vector embedding for the given text.

        Args:
            text: The text to embed

        Returns:
            A list of floats representing the embedding vector
        """
        pass

    @abstractmethod
    def get_dimension(self) -> int:
        """
        Get the dimensionality of embeddings produced by this service.

        Returns:
            The embedding dimension (e.g., 1536 for OpenAI, 384 for MiniLM)
        """
        pass

    @abstractmethod
    def get_model_name(self) -> str:
        """
        Get the name/identifier of the embedding model being used.

        Returns:
            The model name (e.g., 'text-embedding-3-small', 'all-MiniLM-L6-v2')
        """
        pass
