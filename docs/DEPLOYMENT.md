# Deployment Guide

## Pre-Deployment Checklist

1. **JWT Secret**: Generate a cryptographically random string (>= 32 bytes)
2. **Database Password**: Use a strong, unique password
3. **Default User**: Change the seeded operator password via a new Flyway migration or at the application level
4. **CORS Origins**: Restrict to your actual frontend domain(s)
5. **Firebase Security Rules**: Ensure proper rules are configured in the Firebase console

## Docker Deployment

```bash
# Build images
docker compose build

# Start with production environment
DB_PASSWORD=<strong-password> \
JWT_SECRET=<random-32-byte-string> \
CORS_ALLOWED_ORIGINS=https://your-domain.com \
docker compose up -d
```

## Model Weights

YOLO model weights are not included in the Docker image. Provide them at runtime:

```bash
# Option 1: Mount a volume
docker compose up -d  # Uses MODEL_WEIGHTS_DIR env var, default: ./weights

# Option 2: Set model path
AEGIS_YOLO_MODEL=/app/weights/yolo11x.pt docker compose up -d
```

## Health Checks

- Backend: `GET /api/health`
- PostgreSQL: `pg_isready`
- Actuator: `GET /actuator/health`

## Known Limitations

- Firebase and Spring Boot authentication are not yet bridged (token exchange not implemented)
- AI service requires model weights at runtime
- FAISS index is in-memory (lost on restart)
- No horizontal scaling for the AI service
- Incident code generation uses UUID suffix (not sequential)
