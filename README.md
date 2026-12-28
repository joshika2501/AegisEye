# AegisSight

<div align="center">

<img src="https://capsule-render.vercel.app/api?type=rect&color=0:111827,55:243B53,100:7A2948&height=135&section=header&text=AegisSight&fontSize=42&fontColor=F8FAFC&fontAlignY=52" width="100%" alt="AegisSight project banner" />

### AI-assisted detection workflows for camera-based monitoring.

**A computer-vision prototype connecting a Python detection pipeline, a Spring Boot API, PostgreSQL, and a React operator dashboard.**

<p>
  <img src="https://img.shields.io/badge/Frontend-React%20%2B%20Vite-20232A?style=flat-square&logo=react" alt="React and Vite" />
  <img src="https://img.shields.io/badge/Backend-Spring%20Boot-6DB33F?style=flat-square&logo=springboot&logoColor=white" alt="Spring Boot" />
  <img src="https://img.shields.io/badge/AI-Python%20%7C%20YOLO-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python and YOLO" />
  <img src="https://img.shields.io/badge/Database-PostgreSQL-4169E1?style=flat-square&logo=postgresql&logoColor=white" alt="PostgreSQL" />
  <img src="https://img.shields.io/badge/Runtime-Java%2021-ED8B00?style=flat-square&logo=openjdk&logoColor=white" alt="Java 21" />
</p>

</div>

---

## Overview

AegisSight is a surveillance and monitoring prototype built around a clear separation of responsibilities:

- The **Python vision layer** analyses a configured webcam or video source and produces structured detection events.
- The **AI adapter** maps those events to the backend API contract, authenticates, and submits them.
- The **Spring Boot backend** validates and stores structured detections, creates incidents, and generates alerts.
- The **React dashboard** gives an operator a place to review cameras, incidents, and alerts.

The backend receives structured JSON inference results. It does **not** receive, store, stream, or process video.

## System architecture

<div align="center">

```mermaid
flowchart TD
    A[Webcam / Video Source] --> B[Python Vision Pipeline]
    B --> C[AI-to-Backend Adapter]
    C -->|JWT + POST /api/detections| D[Spring Boot REST API]
    D --> E[Validation and Detection Service]
    E --> F[(PostgreSQL)]
    E --> G[Incident Lifecycle]
    G --> H[Alert Generation]
    F --> I[Dashboard API]
    G --> I
    H --> I
    I --> J[React Operator Dashboard]
```

</div>

### Component responsibilities

| Component | Responsibility |
|---|---|
| React + Vite frontend | Operator login, dashboard, incident and alert views, and camera/source metadata UI. |
| Spring Boot core backend | Authentication, camera metadata, detection ingestion, incident lifecycle, alerts, and health endpoint. |
| PostgreSQL | Persistent backend records; Flyway manages schema migrations. |
| Python AI modules | Configurable vehicle detection and tracking utilities. |
| AI-to-backend adapter | Runs the available detector, maps event data to the API contract, obtains a JWT, and posts detections. |

## Detection and incident flow

1. A camera or video source is registered with the backend.
2. The Python pipeline processes the configured video source and produces vehicle detections.
3. The adapter maps the detection information into the V1 JSON contract.
4. The adapter authenticates with the backend and submits `POST /api/detections`.
5. The backend validates the source identifier and payload, persists the detection, and creates an incident.
6. The backend creates an alert when the configured severity or risk-score rules require one.
7. The frontend retrieves incidents, alerts, and camera metadata through authenticated APIs.

## Technology stack

| Layer | Technologies |
|---|---|
| Frontend | React, Vite |
| Backend | Java 21, Spring Boot, Maven Wrapper |
| Database | PostgreSQL, Flyway |
| AI / Computer vision | Python, Ultralytics YOLO, ByteTrack |
| Cross-view utilities | DINOv2, FAISS and camera-graph utilities (separate modules) |
| Integration | Python adapter, REST, JWT |
| Testing | Maven tests with H2 test database |

## Repository structure

```text
.
├── frontend/                  # React + Vite operator dashboard
├── core-backend/              # Spring Boot API and persistence
├── ai/                        # Python detection and cross-view utilities
├── integration/
│   └── ai_adapter/            # Detection-to-API adapter
├── src/                       # Earlier standalone YOLO demos and analytics
├── docs/
│   ├── ARCHITECTURE.md        # Architecture and implementation boundaries
│   └── api-contract/
│       └── backend-api-contract.md
└── datasets/                  # Existing sample / project data
```

## Getting started

The following is the local prototype workflow. Configure credentials through your shell or IDE; do not commit real secrets or local `.env` files.

### Prerequisites

- Git
- Node.js and npm
- Java 21
- Python 3.11+
- PostgreSQL 14+
- A compatible Ultralytics model checkpoint

### 1. Clone the repository

```bash
git clone https://github.com/joshika2501/AegisEye.git
cd AegisEye
```

### 2. Configure PostgreSQL and backend environment

Create a PostgreSQL database and user for the application. For Docker Compose, copy `.env.example` to `.env` and replace the placeholders. For a direct backend run, configure these variables in your terminal or IDE run configuration:

- `DB_URL` — PostgreSQL JDBC URL
- `DB_USERNAME` — database username
- `DB_PASSWORD` — database password
- `JWT_SECRET` — newly generated private signing secret of at least 32 random bytes
- `BOOTSTRAP_OPERATOR_USERNAME` and `BOOTSTRAP_OPERATOR_PASSWORD` — optional together; when both are set, the backend creates the first operator or activates the locked seeded operator. Use a unique password of at least 16 characters.

Optional settings include `SERVER_PORT`, `JWT_EXPIRATION_SECONDS`, `CORS_ALLOWED_ORIGINS`, and `JPA_SHOW_SQL`.

Spring Boot does not automatically load a plain `.env` file. Use a fresh JWT signing secret; do not reuse any credential that may have been committed previously.

For Docker Compose, set `API_PASSWORD` to the same value as `BOOTSTRAP_OPERATOR_PASSWORD` unless you point the adapter at another already provisioned account. Keep both values private.

### 3. Start the backend

From the repository root:

**PowerShell**

```powershell
$env:DB_URL="jdbc:postgresql://localhost:5432/aegissight"
$env:DB_USERNAME="aegissight"
$env:DB_PASSWORD="your-local-database-password"
$env:JWT_SECRET="replace-with-a-private-random-secret-at-least-32-bytes-long"
.\core-backend\mvnw.cmd -f core-backend\pom.xml spring-boot:run
```

**Git Bash**

```bash
export DB_URL=jdbc:postgresql://localhost:5432/aegissight
export DB_USERNAME=aegissight
export DB_PASSWORD='your-local-database-password'
export JWT_SECRET='replace-with-a-private-random-secret-at-least-32-bytes-long'
./core-backend/mvnw -f core-backend/pom.xml spring-boot:run
```

Flyway applies database migrations when the backend starts. The backend defaults to port `8080` unless `SERVER_PORT` is changed.

### 4. Start the frontend

```bash
cd frontend
npm install
npm run dev
```

Set `VITE_API_URL` to the backend URL expected by the frontend configuration (for local development, typically `http://localhost:8080`). Check the frontend environment example and source configuration for the exact variable name and any additional required settings.

### 5. Configure and run the AI adapter

Register the camera/source with the backend first. The adapter's `SOURCE_ID` must exactly match the registered source ID.

Install the Python dependencies from the repository root:

```bash
python -m pip install -r ai/requirements.txt -r integration/ai_adapter/requirements.txt
```

Configure the adapter environment using `integration/ai_adapter/.env.example` as a reference, including the backend URL, operator credentials, source ID, video source, and model setting. Keep credentials private.

Run the adapter from the repository root:

```bash
python -m integration.ai_adapter.run_video
```

`VIDEO_SOURCE` can be a webcam index (for example, `0`), a video-file path, or an RTSP URL. Set `SHOW_PREVIEW=false` for headless operation.

## API overview

All backend routes use the `/api` prefix.

| Method | Endpoint | Purpose |
|---|---|---|
| `POST` | `/api/auth/login` | Authenticate an operator and receive a JWT. |
| `GET` | `/api/health` | Check backend health. |
| `POST` | `/api/detections` | Submit a structured AI inference event. |
| `GET` | `/api/incidents` | List incidents. |
| `GET` | `/api/incidents/{id}` | Retrieve incident details. |
| `PUT` | `/api/incidents/{id}/status` | Update incident lifecycle status. |
| `GET` | `/api/incidents/critical` | List active critical incidents. |
| `GET` | `/api/alerts` | List generated alerts. |
| `GET` | `/api/cameras` | List registered camera metadata. |
| `POST` | `/api/cameras` | Register camera/source metadata. |

See the [V1 backend API contract](docs/api-contract/backend-api-contract.md) for request and response details.

## Testing

Run the Spring Boot backend test suite from the repository root:

```powershell
.\core-backend\mvnw.cmd -f core-backend\pom.xml clean test
```

The backend tests use an in-memory H2 database with the `test` profile. For the AI pipeline and adapter, follow the dependency and execution instructions in their component READMEs.

## Implementation boundaries

This repository is a prototype, and its current limits matter:

- The available `AegisSightEngine` currently detects and crops vehicles. DINOv2, FAISS, cross-view matching, and camera-graph utilities are separate; the full cross-view/navigation pipeline is not orchestrated end to end.
- No custom aerial- or CCTV-trained model weights are included. A generic Ultralytics checkpoint must not be represented as domain-trained performance.
- The adapter's configured risk score and event type are prototype policy values, not outputs from a validated anomaly classifier.
- The current adapter detects vehicles; it does not detect every event type accepted by the backend contract.
- UAV telemetry, fleet control, video streaming/storage, and zone-boundary analytics are outside the current V1 backend contract.
- Real-world deployment requires suitable datasets, model evaluation, camera-specific validation, calibrated risk logic, and operational security review.

These boundaries are documented so that a demo capability is not mistaken for validated production performance.

## Security notes

- Never commit `.env` files, database passwords, JWT secrets, API tokens, or model weights.
- Generate a new JWT signing secret and invalidate tokens associated with any previously exposed key.
- Restrict CORS origins to the intended frontend deployment.
- Use dedicated non-demo operator credentials outside local development.
- Keep large datasets and model checkpoints out of ordinary source-control commits.

## Further documentation

- [Architecture and implementation status](docs/ARCHITECTURE.md)
- [Core backend setup and API details](core-backend/README.md)
- [AI vision modules](ai/README.md)
- [AI-to-backend adapter](integration/ai_adapter/README.md)
- [Backend API contract V1](docs/api-contract/backend-api-contract.md)

---

<div align="center">

**Observe. Detect. Review. Respond.**

</div>
