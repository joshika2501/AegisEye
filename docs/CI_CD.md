# CI/CD Pipeline

## GitHub Actions Workflows

### backend-ci.yml
Triggers on pushes/PRs affecting `core-backend/`.

- **build-and-test**: Java 21, Maven build, PostgreSQL 16 service container, full test suite
- **dependency-check**: Reports available dependency updates

### ai-ci.yml
Triggers on pushes/PRs affecting `ai/`, `tests/`, `integration/`.

- **lint**: Ruff linting and format checking
- **test**: Python 3.11, all dependencies, pytest execution

### security.yml
Triggers on pushes/PRs to main, plus weekly schedule.

- **secret-scan**: TruffleHog verified secret detection
- **python-deps**: pip-audit for known vulnerabilities
- **java-deps**: Maven dependency tree check

### integration-ci.yml
Triggers on Docker-related file changes.

- **validate-docker**: Docker Compose config validation, image builds
- **smoke-test**: Starts PostgreSQL + backend, waits for health check

## Running Locally

```bash
# Backend tests
cd core-backend && ./mvnw test

# Python tests
python -m pytest tests/ -v

# Python linting
pip install ruff && ruff check ai/ integration/ tests/

# Docker build validation
docker compose config --quiet
docker compose build
```
