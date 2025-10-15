# RAG Document Pipeline

A production-ready **Retrieval-Augmented Generation (RAG)** document processing pipeline built with **Python**, **FastAPI**, **PostgreSQL**, and **pgvector**. This system enables semantic search over your documents using vector embeddings.

## 🏗️ Architecture

This project follows **Hexagonal Architecture** (Ports & Adapters) for clean separation of concerns:

```
src/
├── domain/           # Business entities (Document, Chunk, Embedding)
├── ports/            # Abstract interfaces (contracts)
│   ├── repositories/ # Data persistence contracts
│   └── services/     # Business logic contracts
├── adapters/         # Concrete implementations
│   ├── repositories/ # PostgreSQL + pgvector
│   └── services/     # Chunking, Embedding services
├── use_cases/        # Application workflows
├── config.py         # Configuration management
├── dependencies.py   # Dependency injection
└── app.py           # FastAPI application
```

## 🚀 Features

- ✅ **Document Upload & Processing**: Upload PDF/text documents via REST API
- ✅ **Intelligent Chunking**: Automatically splits large documents into manageable pieces
- ✅ **Vector Embeddings**: Supports OpenAI and Sentence Transformers (default: **384 dimensions**)
- ✅ **Semantic Search**: Find similar content using vector similarity
- ✅ **PostgreSQL + pgvector**: Efficient vector storage and search
- ✅ **Clean Architecture**: Easily swap implementations without changing business logic
- ✅ **Production Ready**: Connection pooling, proper error handling, async operations
- ✅ **Comprehensive Logging**: Structured logging across all layers for debugging and monitoring

> **⚠️ IMPORTANT**: Database vector dimension (384) must match embedding model output. See [docs/EMBEDDING_DIMENSIONS.md](docs/EMBEDDING_DIMENSIONS.md)

## 📋 Prerequisites

- **Python 3.11+**
- **PostgreSQL 14+** with **pgvector extension**
- **uv** (recommended) or pip for package management

## 🔧 Setup

### 1. Install Dependencies

Using `uv` (recommended):

```bash
uv sync
```

Or using pip:

```bash
pip install -e .
```

### 2. Setup PostgreSQL with pgvector

#### Option A: Using Docker

```bash
docker run -d \
  --name postgres-pgvector \
  -e POSTGRES_PASSWORD=postgres \
  -e POSTGRES_DB=rag_pipeline \
  -p 5432:5432 \
  pgvector/pgvector:pg16
```

#### Option B: Local PostgreSQL

Install pgvector:

```bash
# On Ubuntu/Debian
sudo apt install postgresql-16-pgvector

# On macOS
brew install pgvector
```

Create database:

```sql
CREATE DATABASE rag_pipeline;
\c rag_pipeline
CREATE EXTENSION vector;
```

### 3. Run Database Migrations

**If creating database for the first time:**

```bash
psql -U postgres -d rag_pipeline -f database/migrations/001_init_schema.sql
```

**If you already ran migrations with wrong dimensions (1536 → 384):**

```bash
# This will drop and recreate the embeddings table with correct dimensions
psql -U postgres -d rag_pipeline -f database/migrations/002_update_vector_dimension.sql
```

> **Note**: The default embedding model (Sentence Transformers) uses **384 dimensions**. See [docs/EMBEDDING_DIMENSIONS.md](docs/EMBEDDING_DIMENSIONS.md) for details.

### 4. Configure Environment

Copy the example environment file:

```bash
cp .env.example .env
```

Edit `.env` with your configuration:

```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=rag_pipeline
DB_USER=postgres
DB_PASSWORD=postgres

# Choose your embedding provider
EMBEDDING_PROVIDER=sentence_transformer  # or 'openai'
EMBEDDING_MODEL=all-MiniLM-L6-v2

# If using OpenAI
# OPENAI_API_KEY=sk-your-api-key-here

# Logging
LOG_LEVEL=INFO  # DEBUG, INFO, WARNING, ERROR, CRITICAL
DEBUG=false
```

> 📝 For detailed logging configuration, see [docs/LOGGING.md](docs/LOGGING.md)

## 🏃 Running the Application

### Development Mode

```bash
fastapi dev src/app.py
```

The API will be available at `http://localhost:8000`

**With debug logging enabled:**

```bash
export DEBUG=true
fastapi dev src/app.py
```

### Production Mode

```bash
fastapi run src/app.py
```

## 📚 API Usage

### 1. Upload a Document

```bash
curl -X POST "http://localhost:8000/documents" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Machine Learning Basics",
    "description": "Introduction to ML concepts",
    "content": "Machine learning is a subset of artificial intelligence...",
    "file_type": "text"
  }'
```

Response:

```json
{
  "document_id": "550e8400-e29b-41d4-a716-446655440000",
  "total_chunks": 3,
  "message": "Document successfully processed and saved"
}
```

### 2. Search for Similar Content

```bash
curl -X POST "http://localhost:8000/search" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What is machine learning?",
    "limit": 5
  }'
```

Response:

```json
{
  "results": [
    {
      "chunk_content": "Machine learning is a subset of artificial intelligence...",
      "document_id": "550e8400-e29b-41d4-a716-446655440000",
      "position": 0,
      "similarity_score": 0.92
    }
  ],
  "total_results": 1
}
```

### 3. Get Document by ID

```bash
curl "http://localhost:8000/documents/550e8400-e29b-41d4-a716-446655440000"
```

### 4. Interactive API Documentation

Visit `http://localhost:8000/docs` for Swagger UI

## 🔄 Document Save Flow

```
1. API receives document → 2. Chunk text → 3. Generate embeddings → 4. Save to PostgreSQL
   (name, description,      (500 tokens      (vector per chunk)      (atomic transaction)
    content)                 per chunk)
```

The flow is handled by the `SaveDocumentUseCase`:

1. **Create document entity** with metadata
2. **Chunk the content** using `TokenChunkingService` (~500 tokens/chunk with overlap)
3. **Generate embeddings** for each chunk using selected embedding service
4. **Save atomically** to database (documents → chunks → embeddings)

## 🎛️ Configuration Options

### Embedding Providers

**Sentence Transformers** (Local, Free):

```env
EMBEDDING_PROVIDER=sentence_transformer
EMBEDDING_MODEL=all-MiniLM-L6-v2  # 384 dimensions
```

**OpenAI** (API, Paid):

```env
EMBEDDING_PROVIDER=openai
EMBEDDING_MODEL=text-embedding-3-small  # 1536 dimensions
OPENAI_API_KEY=sk-your-key-here
```

### Chunking Parameters

```env
CHUNK_SIZE=500      # Target tokens per chunk
CHUNK_OVERLAP=50    # Overlapping tokens between chunks
```

### Logging Configuration

```env
LOG_LEVEL=INFO      # DEBUG for development, INFO for production
DEBUG=false         # Set to true for verbose logging
LOG_FILE=logs/app.log  # Optional: write logs to file
```

See [docs/LOGGING.md](docs/LOGGING.md) for comprehensive logging documentation.

## 🧪 Database Schema

### Tables

- **`documents`**: Document metadata (id, name, description, content, file_type, etc.)
- **`document_chunks`**: Text chunks (id, document_id, content, position, token_count)
- **`document_embeddings`**: Vector embeddings (id, chunk_id, embedding, model_name)

### Indexes

- **HNSW index** on embeddings for fast cosine similarity search
- B-tree indexes on foreign keys and frequently queried columns

## 🛠️ Extending the System

### Adding a New Embedding Provider

1. Create a new service in `src/adapters/services/`:

```python
class MyEmbeddingService(EmbeddingService):
    async def generate_embedding(self, text: str) -> list[float]:
        # Your implementation
        pass
```

2. Register in `src/dependencies.py`:

```python
elif self.config.embedding.provider == "my_provider":
    return MyEmbeddingService(...)
```

3. Update `src/config.py` to add the new provider enum

### Adding PDF Support

Install `PyPDF2` or `pdfplumber`, then:

1. Create a parser in `src/adapters/services/pdf_parser.py`
2. Extract text before passing to the use case
3. Update API to accept file uploads

## 📖 Documentation

### Project Documentation

- [Architecture Guide](docs/ARCHITECTURE.md) - System architecture and design patterns
- [Logging Guide](docs/LOGGING.md) - Comprehensive logging configuration and usage
- [Embedding Dimensions](docs/EMBEDDING_DIMENSIONS.md) - Critical setup information for embeddings
- [Document Parsing](docs/DOCUMENT_PARSING.md) - How document parsing works
- [Use Case Pattern](docs/USE_CASE_PATTERN.md) - Pattern for extending use cases

### External Resources

- [pgvector Documentation](https://github.com/pgvector/pgvector)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Hexagonal Architecture Guide](https://alistair.cockburn.us/hexagonal-architecture/)

## 📝 License

This project is provided as-is for educational and portfolio purposes.

## 🤝 Contributing

This is a showcase project, but suggestions are welcome!

---

**Built with ❤️ using Python, FastAPI, PostgreSQL, and pgvector**
