# Setup script for RAG Document Pipeline (PowerShell/Windows)

Write-Host "🚀 Setting up RAG Document Pipeline..." -ForegroundColor Cyan

# 1. Check if uv is installed
$uvInstalled = Get-Command uv -ErrorAction SilentlyContinue
if (-not $uvInstalled) {
    Write-Host "❌ uv is not installed. Please install it first:" -ForegroundColor Red
    Write-Host "   irm https://astral.sh/uv/install.ps1 | iex" -ForegroundColor Yellow
    exit 1
}

# 2. Install Python dependencies
Write-Host "📦 Installing dependencies..." -ForegroundColor Cyan
uv sync

# 3. Check if Docker is installed
$dockerInstalled = Get-Command docker -ErrorAction SilentlyContinue
if ($dockerInstalled) {
    Write-Host "🐳 Docker found. Starting PostgreSQL with pgvector..." -ForegroundColor Cyan
    docker compose up -d

    Write-Host "⏳ Waiting for PostgreSQL to be ready..." -ForegroundColor Yellow
    Start-Sleep -Seconds 5

    # Wait for PostgreSQL to be ready
    $maxRetries = 10
    $retries = 0
    while ($retries -lt $maxRetries) {
        $result = docker compose exec -T postgres pg_isready -U postgres 2>&1
        if ($LASTEXITCODE -eq 0) {
            break
        }
        Write-Host "   Still waiting for PostgreSQL..." -ForegroundColor Yellow
        Start-Sleep -Seconds 2
        $retries++
    }

    Write-Host "✅ PostgreSQL is ready!" -ForegroundColor Green
} else {
    Write-Host "⚠️  Docker not found. Please ensure PostgreSQL with pgvector is running." -ForegroundColor Yellow
    Write-Host "   Connection string: postgresql://postgres:postgres@localhost:5432/rag_pipeline" -ForegroundColor Yellow
}

# 4. Copy environment file if it doesn't exist
if (-not (Test-Path .env)) {
    Write-Host "📝 Creating .env file from env.example..." -ForegroundColor Cyan
    Copy-Item env.example .env
    Write-Host "✅ .env file created. Update it with your configuration if needed." -ForegroundColor Green
} else {
    Write-Host "ℹ️  .env file already exists. Skipping..." -ForegroundColor Blue
}

Write-Host ""
Write-Host "✅ Setup complete!" -ForegroundColor Green
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Cyan
Write-Host "1. Review and update .env file if needed"
Write-Host "2. Run the application:"
Write-Host "   fastapi dev src/app.py" -ForegroundColor Yellow
Write-Host ""
Write-Host "3. API docs will be available at:"
Write-Host "   http://localhost:8000/docs" -ForegroundColor Yellow