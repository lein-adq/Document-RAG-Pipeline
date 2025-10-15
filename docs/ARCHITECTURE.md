# Architecture Overview

This document explains the architectural decisions and structure of the RAG Document Pipeline.

## Hexagonal Architecture (Ports & Adapters)

This project follows the **Hexagonal Architecture** pattern, also known as **Ports and Adapters**, to achieve:

- ✅ **Separation of Concerns**: Business logic is independent of frameworks and external systems
- ✅ **Testability**: Easy to test with mock implementations
- ✅ **Flexibility**: Easy to swap implementations (e.g., switch from OpenAI to local embeddings)
- ✅ **Maintainability**: Clear boundaries between layers

### Layers

```
┌─────────────────────────────────────────────────────────────┐
│                     Presentation Layer                      │
│                     (FastAPI - app.py)                      │
└───────────────────┬─────────────────────────────────────────┘
                    │
┌───────────────────▼─────────────────────────────────────────┐
│                     Use Cases Layer                         │
│            (SaveDocumentUseCase - use_cases/)               │
└───────┬───────────────────────────────────┬─────────────────┘
        │                                   │
┌───────▼────────────┐             ┌────────▼────────────────┐
│ Ports (Interfaces) │             │   Domain Entities       │
│   - Repositories   │             │   - Document            │
│   - Services       │             │   - Chunk               │
└───────┬────────────┘             │   - Embedding           │
        │                          └─────────────────────────┘
┌───────▼──────────────────────────────────────────────────┐
│              Adapters (Implementations)                  │
│   - PostgresDocumentRepository                           │
│   - TokenChunkingService                                 │
│   - OpenAIEmbeddingService                               │
│   - SentenceTransformerService                           │
└──────────────────────────────────────────────────────────┘
```

## Directory Structure

```
src/
├── domain/                    # Core business logic (no dependencies)
│   ├── entities/              # Business entities
│   │   ├── document.py        # Document entity
│   │   ├── document_chunk.py  # Chunk entity
│   │   └── document_embedding.py # Embedding entity
│   └── value_objects/         # Value objects (future use)
│
├── ports/                     # Abstract interfaces (contracts)
│   ├── repositories/
│   │   └── document_repository.py  # Repository contract
│   └── services/
│       ├── embedding_service.py    # Embedding service contract
│       └── chunking_service.py     # Chunking service contract
│
├── adapters/                  # Concrete implementations
│   ├── repositories/
│   │   └── postgres_document_repository.py  # PostgreSQL implementation
│   └── services/
│       ├── token_chunking_service.py         # Token-based chunking
│       ├── openai_embedding_service.py       # OpenAI embeddings
│       └── sentence_transformer_service.py   # Local embeddings
│
├── use_cases/                 # Application workflows
│   └── save_document.py       # Save document workflow
│
├── config.py                  # Configuration management
├── dependencies.py            # Dependency injection container
└── app.py                     # FastAPI application (entry point)
```

## Data Flow: Saving a Document

```
1. POST /documents
   └─> FastAPI endpoint receives request
       └─> Creates SaveDocumentUseCase with dependencies
           └─> Calls use_case.execute()
               │
               ├─> ChunkingService.chunk_text()
               │   └─> Returns list of DocumentChunk entities
               │
               ├─> For each chunk:
               │   └─> EmbeddingService.generate_embedding()
               │       └─> Returns embedding vector
               │
               └─> DocumentRepository.save()
                   └─> Atomic transaction:
                       1. INSERT INTO documents
                       2. INSERT INTO document_chunks (bulk)
                       3. INSERT INTO document_embeddings (bulk)
                   └─> Returns document_id
```

## Database Schema

### Tables

**`documents`** - Main document metadata

- `id` (UUID, PK)
- `name` (VARCHAR)
- `description` (TEXT)
- `content` (TEXT) - Full document content
- `file_type` (VARCHAR)
- `upload_date` (TIMESTAMP)
- `total_chunks` (INTEGER)

**`document_chunks`** - Text chunks

- `id` (UUID, PK)
- `document_id` (UUID, FK → documents.id)
- `content` (TEXT) - Chunk text
- `position` (INTEGER) - Order in document
- `token_count` (INTEGER)

**`document_embeddings`** - Vector embeddings

- `id` (UUID, PK)
- `chunk_id` (UUID, FK → document_chunks.id)
- `embedding` (VECTOR) - The vector representation
- `model_name` (VARCHAR)
- `dimension` (INTEGER)

### Indexes

- **HNSW index** on `embedding` for fast cosine similarity search
- B-tree indexes on foreign keys for joins
- Index on `upload_date` for sorting

## Dependency Injection

The `DependencyContainer` class manages all dependencies:

```python
# Configuration determines which implementations to use
config = AppConfig.from_env()
container = DependencyContainer(config)

# Container provides fully-configured instances
use_case = await container.get_save_document_use_case()
```

This approach:

- Centralizes object creation
- Makes testing easier (inject mocks)
- Follows SOLID principles (Dependency Inversion)

## Configuration

Environment variables control behavior:

```env
# Database selection (PostgreSQL only currently)
DB_HOST=localhost
DB_NAME=rag_pipeline

# Embedding provider selection
EMBEDDING_PROVIDER=sentence_transformer  # or 'openai'
EMBEDDING_MODEL=all-MiniLM-L6-v2

# Chunking parameters
CHUNK_SIZE=500
CHUNK_OVERLAP=50
```

## Why This Architecture?

### ✅ Benefits

1. **Easy to Test**: Mock interfaces instead of concrete implementations
2. **Easy to Extend**: Add new embedding providers without touching business logic
3. **Framework Independence**: Could swap FastAPI for Flask/Django without changing use cases
4. **Database Independence**: Could add MongoDB adapter alongside PostgreSQL
5. **Clear Boundaries**: Each layer has a single responsibility

### 📊 Trade-offs

1. **More Files**: More abstraction means more files to navigate
2. **Learning Curve**: Developers need to understand the pattern
3. **Initial Overhead**: Takes longer to set up than a simple CRUD app

For this RAG pipeline, the benefits outweigh the costs because:

- We need to swap embedding providers (OpenAI vs local)
- Requirements may change (add more vector DBs, different chunking strategies)
- This is a portfolio/showcase piece demonstrating best practices

## Extension Points

### Adding a New Embedding Provider

1. Create adapter in `src/adapters/services/`:

```python
class CohereEmbeddingService(EmbeddingService):
    async def generate_embedding(self, text: str) -> list[float]:
        # Implementation
```

2. Register in `src/dependencies.py`:

```python
elif provider == EmbeddingProvider.COHERE:
    return CohereEmbeddingService(...)
```

3. Add to config enum in `src/config.py`

**No changes to use cases or domain layer!**

### Adding File Upload Support

1. Create parser adapter (e.g., `PDFParserService`)
2. Update FastAPI endpoint to accept files
3. Parse file → extract text → pass to existing use case

**Core workflow remains unchanged!**

## Best Practices Demonstrated

- ✅ **SOLID Principles**: Each class has a single responsibility
- ✅ **DRY**: Reusable components through interfaces
- ✅ **Dependency Inversion**: Depend on abstractions, not concretions
- ✅ **Separation of Concerns**: Business logic separate from infrastructure
- ✅ **Type Hints**: Full type annotations for better IDE support
- ✅ **Async/Await**: Efficient I/O operations
- ✅ **Connection Pooling**: Proper resource management
- ✅ **Atomic Transactions**: Data consistency guarantees
- ✅ **Comprehensive Documentation**: Docstrings on all public interfaces

## Testing Strategy (Future)

```
tests/
├── unit/
│   ├── domain/        # Test entities
│   ├── use_cases/     # Test with mocked ports
│   └── adapters/      # Test each adapter independently
├── integration/
│   └── test_save_flow.py  # Test full workflow with test DB
└── e2e/
    └── test_api.py        # Test via HTTP endpoints
```

Mock the ports, test the use cases:

```python
mock_repo = Mock(spec=DocumentRepository)
mock_chunking = Mock(spec=ChunkingService)
mock_embedding = Mock(spec=EmbeddingService)

use_case = SaveDocumentUseCase(mock_repo, mock_chunking, mock_embedding)
```

This architecture makes testing straightforward!
