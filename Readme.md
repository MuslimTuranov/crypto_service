# Crypto Service

Service for collecting `btc_usd` and `eth_usd` index prices from Deribit every minute and exposing stored data via FastAPI.

## Features

- FastAPI external API with three required GET endpoints
- Celery worker and Celery Beat for scheduled price collection
- PostgreSQL for persistent storage
- Redis as Celery broker/backend
- `aiohttp` client for Deribit requests
- Unit tests for key API behavior

## Project Structure

```text
app/
  api/          FastAPI endpoints
  core/         database setup
  models/       SQLAlchemy models
  schemas/      Pydantic schemas
  services/     Deribit client
  worker/       Celery tasks
tests/          API tests
```

## API Endpoints

- `GET /api/v1/prices/?ticker=btc_usd` - all saved records for a ticker
- `GET /api/v1/prices/latest?ticker=btc_usd` - latest saved price
- `GET /api/v1/prices/filter?ticker=btc_usd&start_ts=1700000000&end_ts=1700003600` - records in a timestamp range

## Local Run

1. Create and activate a virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Make sure PostgreSQL and Redis are available.
4. Set environment variables:

```bash
DATABASE_URL=postgresql://user:password@localhost:5432/crypto_db
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0
```

5. Start the API:

```bash
uvicorn app.main:app --reload
```

6. Start Celery worker:

```bash
celery -A app.worker.tasks worker --loglevel=info
```

7. Start Celery Beat:

```bash
celery -A app.worker.tasks beat --loglevel=info
```

## Docker Run

```bash
docker compose up --build
```

Services:

- API: `http://localhost:8000`
- Swagger UI: `http://localhost:8000/docs`
- PostgreSQL: `localhost:5432`
- Redis: `localhost:6379`

## Running Tests

```bash
pytest -q
```

## Design Decisions

1. FastAPI is used for a simple and explicit HTTP API with automatic OpenAPI docs.
2. SQLAlchemy ORM keeps persistence logic straightforward and readable for a junior-level service.
3. Celery Beat triggers periodic tasks every 60 seconds, while the worker performs data fetching and persistence.
4. Deribit access is isolated in `DeribitClient`, which keeps third-party integration separate from API and storage concerns.
5. UNIX timestamps are stored as integers because that is the format required by the assignment and it simplifies range filtering.
6. Redis is used because Celery needs a broker; keeping it separate from the API and PostgreSQL matches common production practice.
