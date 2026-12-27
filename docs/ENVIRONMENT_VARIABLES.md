# Environment Variables Reference

## Backend (core-backend)

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `SERVER_PORT` | No | `8080` | HTTP server port |
| `DB_URL` | Yes | — | PostgreSQL JDBC URL |
| `DB_USERNAME` | Yes | — | Database username |
| `DB_PASSWORD` | Yes | — | Database password |
| `JWT_SECRET` | Yes | — | HMAC-SHA signing key (>= 32 bytes) |
| `JWT_EXPIRATION_SECONDS` | No | `86400` | JWT token lifetime |
| `CORS_ALLOWED_ORIGINS` | No | — | Comma-separated allowed origins |
| `JPA_SHOW_SQL` | No | `false` | Log SQL queries |

## AI Pipeline

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `AEGIS_YOLO_MODEL` | No | `yolo11x.pt` (from config.yaml) | Path to YOLO model weights |
| `AEGIS_SKIP_MODEL_LOAD` | No | — | Set to skip model loading (CI/testing) |

## Integration Adapter

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `API_BASE_URL` | No | `http://localhost:8080` | Backend API URL |
| `API_USERNAME` | Yes | — | Backend login username |
| `API_PASSWORD` | Yes | — | Backend login password |
| `SOURCE_ID` | Yes | — | Camera/source identifier |
| `AI_EVENT_TYPE` | No | `VEHICLE_ANOMALY` | Detection event type |
| `AI_RISK_SCORE` | Yes | — | Risk score (0–100) |
| `AI_MIN_VEHICLES_FOR_EVENT` | No | `1` | Min vehicles to trigger event |
| `AI_EVENT_COOLDOWN_SECONDS` | No | `60` | Cooldown between events |
| `VIDEO_SOURCE` | No | `0` | Video source (file path or webcam index) |
| `SHOW_PREVIEW` | No | `true` | Show OpenCV preview window |

## Frontend

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `VITE_FIREBASE_API_KEY` | No | Hardcoded fallback | Firebase API key |
| `VITE_FIREBASE_AUTH_DOMAIN` | No | Hardcoded fallback | Firebase auth domain |
| `VITE_FIREBASE_PROJECT_ID` | No | Hardcoded fallback | Firebase project ID |
| `VITE_FIREBASE_STORAGE_BUCKET` | No | Hardcoded fallback | Firebase storage bucket |
| `VITE_FIREBASE_MESSAGING_SENDER_ID` | No | Hardcoded fallback | Firebase messaging sender ID |
| `VITE_FIREBASE_APP_ID` | No | Hardcoded fallback | Firebase app ID |
| `VITE_FIREBASE_MEASUREMENT_ID` | No | Hardcoded fallback | Firebase Analytics ID |

All `VITE_` variables are exposed to the browser at build time. Firebase client keys are not secrets.
