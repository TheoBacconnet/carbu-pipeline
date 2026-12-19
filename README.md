# carbu-pipeline

End-to-end data pipeline on French fuel prices open data: ingestion in Python, storage in PostgreSQL, transformation with dbt, orchestration with Airflow.

## Context

Source: [Prix des carburants en France – Flux instantané – v2](https://data.economie.gouv.fr/explore/dataset/prix-des-carburants-en-france-flux-instantane-v2/) (data.economie.gouv.fr). The feed only exposes current prices, so the pipeline collects it regularly to build a price history.

## Architecture

TODO: diagram (API → raw → dbt staging → marts → dashboard, orchestrated by Airflow)

## Stack

- **Ingestion:** Python 3.12, requests, psycopg 3
- **Storage:** PostgreSQL 16 (Docker Compose)
- **Transformation:** dbt-postgres
- **Orchestration:** Airflow (coming)
- **Tooling:** uv, Ruff, GitHub Actions (coming)

## Getting started

Prerequisites: Docker, [uv](https://docs.astral.sh/uv/).

```bash
# 1. Create your .env from the template and fill in your credentials
cp .env.example .env

# 2. Start PostgreSQL
docker compose up -d

# 3. Create the virtual environment and install dependencies
uv sync

# 4. (Optional) Check the database and API connections
uv run python ingestion/check_db.py
uv run python ingestion/check_api.py

# 5. Run the ingestion
uv run python ingestion/ingestion.py
```

## Project structure

```
.
├── ingestion/            # Python ingestion scripts
├── transform/carbu/      # dbt project
├── docker-compose.yml
├── .env.example
└── pyproject.toml
```

## Design choices

- **Raw layer is append-only.** Each run inserts a full snapshot of the feed; nothing is updated or deleted. Ingestion only collects and stores data. Cleaning and deduplication are handled downstream by dbt. This keeps the ingestion code simple and easy to maintain, and allows dbt models to be rebuilt at any time without calling the API again.
- **One row per station, stored as JSONB.** Table `raw.fuel_prices` holds an auto-generated `id`, an `ingested_at` timestamp and the station record as-is in a `payload` JSONB column. Parsing and typing happen later in dbt.
- **HTTP retries with exponential backoff.** Transient errors (429, 5xx) are retried with increasing delays, so a temporary API failure doesn't break the run. Non-transient errors fail fast.

## Roadmap

- [x] 1. Environment setup
- [x] 2. Ingestion
- [ ] 3. dbt modeling
- [ ] 4. Historization
- [ ] 5. Orchestration (Airflow)
- [ ] 6. Dashboard
- [ ] 7. CI / industrialization