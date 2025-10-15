-- Enable pgvector extension for vector similarity search
CREATE EXTENSION IF NOT EXISTS vector;

-- Documents table: stores document metadata
CREATE TABLE IF NOT EXISTS documents (
    id UUID PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    content TEXT NOT NULL,
    file_type VARCHAR(50) DEFAULT 'text',
    upload_date TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    total_chunks INTEGER DEFAULT 0,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Document chunks table: stores text chunks from documents
CREATE TABLE IF NOT EXISTS document_chunks (
    id UUID PRIMARY KEY,
    document_id UUID NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    content TEXT NOT NULL,
    position INTEGER NOT NULL,
    token_count INTEGER NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT unique_document_position UNIQUE (document_id, position)
);

-- Document embeddings table: stores vector embeddings for chunks
-- Note: vector dimension should match your embedding model
-- OpenAI text-embedding-3-small: 1536
-- Sentence Transformers all-MiniLM-L6-v2: 384 (DEFAULT)
CREATE TABLE IF NOT EXISTS document_embeddings (
    id UUID PRIMARY KEY,
    chunk_id UUID NOT NULL REFERENCES document_chunks(id) ON DELETE CASCADE,
    embedding VECTOR(384) NOT NULL,  -- Default: SentenceTransformer dimension
    model_name VARCHAR(100) NOT NULL,
    dimension INTEGER NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT unique_chunk_embedding UNIQUE (chunk_id)
);

-- Indexes for performance

-- Index on document upload date for sorting
CREATE INDEX IF NOT EXISTS idx_documents_upload_date ON documents(upload_date DESC);

-- Index on document chunks for faster lookups
CREATE INDEX IF NOT EXISTS idx_chunks_document_id ON document_chunks(document_id);
CREATE INDEX IF NOT EXISTS idx_chunks_position ON document_chunks(document_id, position);

-- Index on embeddings for chunk lookup
CREATE INDEX IF NOT EXISTS idx_embeddings_chunk_id ON document_embeddings(chunk_id);

-- HNSW index for fast vector similarity search
-- HNSW (Hierarchical Navigable Small World) is good for high-recall scenarios
-- m: maximum number of connections per layer (16 is default)
-- ef_construction: size of dynamic candidate list (64 is default)
CREATE INDEX IF NOT EXISTS idx_embeddings_vector_hnsw 
ON document_embeddings 
USING hnsw (embedding vector_cosine_ops)
WITH (m = 16, ef_construction = 64);

-- Alternative: IVFFlat index (faster build, but may require tuning)
-- Uncomment if you prefer IVFFlat over HNSW:
-- CREATE INDEX IF NOT EXISTS idx_embeddings_vector_ivfflat 
-- ON document_embeddings 
-- USING ivfflat (embedding vector_cosine_ops)
-- WITH (lists = 100);

-- Function to update the updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Trigger to automatically update updated_at on documents
CREATE TRIGGER update_documents_updated_at 
    BEFORE UPDATE ON documents
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- Comments for documentation
COMMENT ON TABLE documents IS 'Stores document metadata and full content';
COMMENT ON TABLE document_chunks IS 'Stores text chunks split from documents for embedding';
COMMENT ON TABLE document_embeddings IS 'Stores vector embeddings for document chunks';
COMMENT ON COLUMN document_embeddings.embedding IS 'Vector embedding for semantic search';
COMMENT ON INDEX idx_embeddings_vector_hnsw IS 'HNSW index for fast cosine similarity search';
