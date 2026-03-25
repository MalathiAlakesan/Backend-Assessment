# Backend Developer Technical Assessment

A 3-service data pipeline built with Flask, FastAPI, and PostgreSQL — orchestrated via Docker Compose.

## Architecture

```
Flask (port 5000) → FastAPI (port 8000) → PostgreSQL (port 5432)
```

- **Flask Mock Server** — Serves 22 customers from a JSON file with pagination
- **FastAPI Pipeline Service** — Fetches from Flask, upserts into PostgreSQL, and exposes query endpoints
- **PostgreSQL** — Persistent customer data store

---

## Prerequisites

- Docker Desktop (running)
- Docker Compose v2+

---

## Quick Start

```bash
# 1. Clone / unzip the project
cd project-root

# 2. Start all services
docker-compose up -d --build

# 3. Wait ~15 seconds for services to be healthy, then ingest data
curl -X POST http://localhost:8000/api/ingest
```

---

## Testing the Endpoints

### Flask Mock Server (port 5000)

```bash
# Health check
curl http://localhost:5000/api/health

# Get paginated customers
curl "http://localhost:5000/api/customers?page=1&limit=5"

# Get single customer
curl http://localhost:5000/api/customers/CUST001
```

### FastAPI Pipeline Service (port 8000)

```bash
# Health check
curl http://localhost:8000/api/health

# Trigger ingestion (fetches all from Flask → upserts to PostgreSQL)
curl -X POST http://localhost:8000/api/ingest

# Get paginated customers from database
curl "http://localhost:8000/api/customers?page=1&limit=5"

# Get single customer from database
curl http://localhost:8000/api/customers/CUST001
```

---

## Project Structure

```
project-root/
├── docker-compose.yml
├── README.md
├── mock-server/
│   ├── app.py               # Flask routes
│   ├── data/customers.json  # 22 customer records
│   ├── Dockerfile
│   └── requirements.txt
└── pipeline-service/
    ├── main.py              # FastAPI routes
    ├── database.py          # SQLAlchemy engine + session
    ├── models/
    │   └── customer.py      # ORM model
    ├── services/
    │   └── ingestion.py     # Fetch + upsert logic
    ├── Dockerfile
    └── requirements.txt
```

---

## Key Design Decisions

- **Auto-pagination**: The ingestion service loops through all Flask pages automatically until all records are fetched.
- **Upsert logic**: Uses PostgreSQL `ON CONFLICT DO UPDATE` so re-running `/api/ingest` is idempotent.
- **Healthchecks**: `docker-compose` waits for each service to be healthy before starting dependents, avoiding race conditions.
- **Type conversion**: Raw JSON strings are parsed into proper Python types (date, Decimal, datetime) before DB insertion.

---

## Stopping Services

```bash
docker-compose down          # Stop containers
docker-compose down -v       # Stop + remove volumes (wipes DB)
```
