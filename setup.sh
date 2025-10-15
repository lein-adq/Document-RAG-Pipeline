#!/bin/bash
# Setup script for RAG Document Pipeline

set -e

echo "🚀 Setting up RAG Document Pipeline..."

# 1. Check if uv is installed
if ! command -v uv &> /dev/null; then
    echo "❌ uv is not installed. Please install it first:"
    echo "   curl -LsSf https://astral.sh/uv/install.sh | sh"
    exit 1
fi

# 2. Install Python dependencies
echo "📦 Installing dependencies..."
uv sync

# 3. Check if Docker is installed
if command -v docker &> /dev/null; then
    echo "🐳 Docker found. Starting PostgreSQL with pgvector..."
    docker compose up -d
    
    echo "⏳ Waiting for PostgreSQL to be ready..."
    sleep 5
    
    # Check if database is ready
    until docker compose exec -T postgres pg_isready -U postgres > /dev/null 2>&1; do
        echo "   Still waiting for PostgreSQL..."
        sleep 2
    done
    
    echo "✅ PostgreSQL is ready!"
else
    echo "⚠️  Docker not found. Please ensure PostgreSQL with pgvector is running."
    echo "   Connection string: postgresql://postgres:postgres@localhost:5432/rag_pipeline"
fi

# 4. Copy environment file if it doesn't exist
if [ ! -f .env ]; then
    echo "📝 Creating .env file from env.example..."
    cp env.example .env
    echo "✅ .env file created. Update it with your configuration if needed."
else
    echo "ℹ️  .env file already exists. Skipping..."
fi

echo ""
echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Review and update .env file if needed"
echo "2. Run the application:"
echo "   fastapi dev src/app.py"
echo ""
echo "3. API docs will be available at:"
echo "   http://localhost:8000/docs"