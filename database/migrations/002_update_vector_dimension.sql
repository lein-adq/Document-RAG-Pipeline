-- Migration to update vector dimension from 1536 to 384
-- Run this if you already created the database with the old schema

-- This migration is necessary because:
-- 1. The default embedding provider is Sentence Transformers (384 dim)
-- 2. The original schema was set to 1536 (OpenAI dimensions)
-- 3. pgvector requires exact dimension match

-- WARNING: This will drop existing embeddings data!
-- If you have production data, backup first and consider a data migration

-- Step 1: Drop the old embeddings table (this will cascade and delete embeddings)
DROP TABLE IF EXISTS document_embeddings CASCADE;

-- Step 2: Recreate with correct dimension (384 for Sentence Transformers)
CREATE TABLE IF NOT EXISTS document_embeddings (
    id UUID PRIMARY KEY,
    chunk_id UUID NOT NULL REFERENCES document_chunks(id) ON DELETE CASCADE,
    embedding VECTOR(384) NOT NULL,  -- Updated: SentenceTransformer dimension
    model_name VARCHAR(100) NOT NULL,
    dimension INTEGER NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT unique_chunk_embedding UNIQUE (chunk_id)
);

-- Step 3: Recreate indexes
CREATE INDEX IF NOT EXISTS idx_embeddings_chunk_id ON document_embeddings(chunk_id);

-- HNSW index for fast vector similarity search
CREATE INDEX IF NOT EXISTS idx_embeddings_vector_hnsw 
ON document_embeddings 
USING hnsw (embedding vector_cosine_ops)
WITH (m = 16, ef_construction = 64);

-- Add comment
COMMENT ON TABLE document_embeddings IS 'Stores vector embeddings for document chunks (384 dimensions for SentenceTransformer)';
