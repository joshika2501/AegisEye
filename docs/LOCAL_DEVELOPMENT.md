# Local Development Setup

## Prerequisites

- Java 21 (Temurin recommended)
- Python 3.11+
- PostgreSQL 16
- Node.js 18+ (for frontend)
- Docker and Docker Compose (optional, for containerized setup)

## Backend

```bash
cd core-backend

# Create .env from template
cp .env.example .env
# Edit .env with your database credentials and a JWT secret

# Create database
createdb aegissight

# Build and run
./mvnw spring-boot:run

# Run tests
./mvnw test
```

The backend starts on `http://localhost:8080`. Flyway runs migrations automatically.

## AI Pipeline

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows

# Install dependencies
pip install -r ai/requirements.txt
pip install -r ai/requirements-crossview.txt
pip install -r integration/ai_adapter/requirements.txt

# Download YOLO model (first run downloads automatically)
# Or set AEGIS_YOLO_MODEL to a local path

# Run tests
pip install pytest
python -m pytest tests/ -v
```

## Frontend

```bash
cd frontend

# Create .env from template (optional — works without it)
cp .env.example .env

npm install
npm run dev
```

The frontend starts on `http://localhost:5173`.

## Docker Compose (Full Stack)

```bash
# Start all services
docker compose up -d

# Check health
docker compose ps
curl http://localhost:8080/api/health

# View logs
docker compose logs -f backend

# Stop
docker compose down
```

Model weights must be provided at runtime for the AI service. See `docs/AI_PIPELINE.md`.

## Environment Variables

See `docs/ENVIRONMENT_VARIABLES.md` for a complete reference.
