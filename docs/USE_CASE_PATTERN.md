# Use Case Pattern in Hexagonal Architecture

## 🎯 The Rule: Each Business Action = One Use Case

In hexagonal architecture, **every business operation should be encapsulated in a use case**. This includes:

- ✅ **SaveDocument** - Saving a document
- ✅ **SearchDocuments** - Searching for documents
- ✅ **UpdateDocument** - Updating a document (future)
- ✅ **DeleteDocument** - Deleting a document (future)
- ✅ **GetDocumentById** - Retrieving a document (could be)

## ❌ What We Had Before (Anti-pattern)

### Search Router (Wrong)

```python
@router.post("/search")
async def search_documents(
    request: SearchRequest,
    repository: Annotated[DocumentRepository, Depends(get_repository)],
    embedding_service: Annotated[EmbeddingService, Depends(get_service)],
):
    # ❌ WRONG: Business logic in the controller
    query_embedding = await embedding_service.generate_embedding(request.query)
    results = await repository.search_by_similarity(query_embedding, request.limit)
    return results
```

### Problems:

1. ❌ **Business logic in presentation layer** (violates separation of concerns)
2. ❌ **Hard to test** (need to mock HTTP layer)
3. ❌ **Not reusable** (can't call from CLI, background job, etc.)
4. ❌ **No validation** (limits, query validation scattered)
5. ❌ **Can't add features** (caching, logging, filtering) without changing controller

## ✅ What We Have Now (Correct Pattern)

### Use Case Layer

```python
# src/use_cases/search_documents.py
class SearchDocumentsUseCase:
    """Encapsulates search business logic."""

    def __init__(self, repository: DocumentRepository, embedding_service: EmbeddingService):
        self._repository = repository
        self._embedding_service = embedding_service

    async def execute(self, query: str, limit: int = 10):
        # Validation
        if not query.strip():
            raise ValueError("Query cannot be empty")
        if limit < 1 or limit > 100:
            raise ValueError("Limit must be between 1 and 100")

        # Business logic
        query_embedding = await self._embedding_service.generate_embedding(query)
        results = await self._repository.search_by_similarity(query_embedding, limit)

        # Could add more here:
        # - Filter results by permissions
        # - Re-rank results
        # - Cache results
        # - Log searches

        return results
```

### Thin Controller

```python
# src/presentation/api/v1/routers/search.py
@router.post("/search")
async def search_documents(
    request: SearchRequest,
    use_case: Annotated[SearchDocumentsUseCase, Depends(get_use_case)],
):
    """Handle HTTP request."""
    try:
        results = await use_case.execute(query=request.query, limit=request.limit)
        return format_response(results)
    except ValueError as e:
        raise HTTPException(400, detail=str(e))
```

### Benefits:

1. ✅ **Separation of concerns** (business logic separate from HTTP)
2. ✅ **Easy to test** (no HTTP mocking needed)
3. ✅ **Reusable** (call from API, CLI, background jobs, GraphQL, etc.)
4. ✅ **Centralized validation** (in one place)
5. ✅ **Easy to extend** (add caching, logging without touching controllers)

## 📐 Architecture Layers

```
┌─────────────────────────────────────────────────────────┐
│         PRESENTATION LAYER (HTTP Adapter)               │
│  - Handle HTTP requests/responses                       │
│  - Validate DTOs (Pydantic)                             │
│  - Format errors                                        │
│  - Thin controllers                                     │
└────────────────┬────────────────────────────────────────┘
                 │ calls
┌────────────────▼────────────────────────────────────────┐
│              USE CASE LAYER                              │
│  - Business workflows                                   │
│  - Orchestrate multiple services/repositories           │
│  - Business validation                                  │
│  - Transaction boundaries                               │
│  - Independent of frameworks                            │
└────────────────┬────────────────────────────────────────┘
                 │ uses
┌────────────────▼────────────────────────────────────────┐
│              PORTS (Interfaces)                         │
│  - Repository interfaces                                │
│  - Service interfaces                                   │
└────────────────┬────────────────────────────────────────┘
                 │ implemented by
┌────────────────▼────────────────────────────────────────┐
│              ADAPTERS (Implementations)                 │
│  - PostgresDocumentRepository                           │
│  - SentenceTransformerService                           │
│  - External APIs                                        │
└─────────────────────────────────────────────────────────┘
```

## 🎯 When to Create a Use Case

### ✅ Always Create a Use Case For:

1. **Business operations** that change state
   - SaveDocument
   - UpdateDocument
   - DeleteDocument
2. **Business operations** that query with logic
   - SearchDocuments (embedding + similarity search)
   - GetDocumentsByUser (filtering, permissions)
3. **Complex queries** with multiple steps
   - GenerateDocumentReport (query + aggregate + format)
4. **Operations** involving multiple repositories
   - MigrateDocument (read from old, write to new)

### 🤔 Optional Use Case For:

Simple CRUD operations with no logic:

- GetDocumentById (just a direct repository call)
- ListAllDocuments (just a direct repository call)

**Rule of thumb**: If it's just a direct repository call with no logic, you _could_ skip the use case. But creating one doesn't hurt and makes the architecture more consistent.

## 📝 Use Case Template

```python
"""Use case for [business operation]."""

from ..domain.entities.your_entity import YourEntity
from ..ports.repositories.your_repository import YourRepository
from ..ports.services.your_service import YourService


class YourOperationUseCase:
    """
    Use case for [description].

    This orchestrates the [operation] flow:
    1. [Step 1]
    2. [Step 2]
    3. [Step 3]

    Following the hexagonal architecture pattern, this use case depends on
    abstractions (ports) rather than concrete implementations (adapters).
    """

    def __init__(
        self,
        repository: YourRepository,
        service: YourService,
    ):
        """
        Initialize the use case with its dependencies.

        Args:
            repository: Repository for data access
            service: Service for business logic
        """
        self._repository = repository
        self._service = service

    async def execute(self, param1: str, param2: int) -> YourEntity:
        """
        Execute the [operation] workflow.

        Args:
            param1: Description
            param2: Description

        Returns:
            Description of return value

        Raises:
            ValueError: If validation fails
            Exception: If operation fails
        """
        # Step 1: Validate input
        if not param1:
            raise ValueError("param1 cannot be empty")

        # Step 2: Execute business logic
        result = await self._service.do_something(param1)

        # Step 3: Persist changes
        entity = await self._repository.save(result)

        # Step 4: Return result
        return entity
```

## 🔬 Testing Use Cases

### Unit Testing (No Framework)

```python
def test_search_documents_validates_query():
    # Arrange
    mock_repository = Mock(spec=DocumentRepository)
    mock_embedding = Mock(spec=EmbeddingService)
    use_case = SearchDocumentsUseCase(mock_repository, mock_embedding)

    # Act & Assert
    with pytest.raises(ValueError, match="Query cannot be empty"):
        await use_case.execute(query="", limit=10)

    # Verify repository was never called
    mock_repository.search_by_similarity.assert_not_called()
```

### Integration Testing (With Real Services)

```python
async def test_search_documents_end_to_end(test_db):
    # Arrange
    config = AppConfig.default()
    container = DependencyContainer(config)
    use_case = await container.get_search_documents_use_case()

    # Act
    results = await use_case.execute(query="machine learning", limit=5)

    # Assert
    assert len(results) <= 5
    assert all(isinstance(r, tuple) for r in results)
```

## 🚀 Current Use Cases in Our Project

### 1. SaveDocumentUseCase ✅

**Purpose**: Upload and process documents  
**Steps**:

1. Create document entity
2. Chunk content
3. Generate embeddings
4. Save to database

**Called by**:

- `POST /api/v1/documents` endpoint
- Could also be called by: CLI, background worker, GraphQL resolver

### 2. SearchDocumentsUseCase ✅

**Purpose**: Search documents by semantic similarity  
**Steps**:

1. Validate query and limit
2. Generate query embedding
3. Search similar chunks
4. Return results

**Called by**:

- `POST /api/v1/search` endpoint
- Could also be called by: CLI search, internal recommendation engine

## 💡 Key Takeaways

1. ✅ **Each business action = one use case**
2. ✅ **Use cases contain business logic** (not controllers)
3. ✅ **Controllers stay thin** (HTTP concerns only)
4. ✅ **Use cases depend on ports** (not adapters)
5. ✅ **Use cases are framework-agnostic** (no FastAPI imports)
6. ✅ **Use cases are testable** (easy to mock dependencies)
7. ✅ **Use cases are reusable** (call from anywhere)

## 🎓 Your Question Was Perfect!

You asked: _"Shouldn't each action be a use case?"_

**Answer**: YES! 🎯

The search endpoint was directly calling the repository and embedding service, which:

- Mixed business logic with presentation layer
- Made it harder to test
- Couldn't be reused outside the API
- Violated hexagonal architecture principles

Now with `SearchDocumentsUseCase`, we have:

- ✅ Clean separation of concerns
- ✅ Business logic in the right layer
- ✅ Easy to test and reuse
- ✅ Proper hexagonal architecture

This is **exactly** how professional applications should be structured! 🏆
