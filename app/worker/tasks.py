import asyncio
import os
from celery import Celery
from app.core.database import SessionLocal, init_db
from app.models.price import CurrencyPrice
from app.services.deribit_client import DeribitClient

CELERY_BROKER_URL = os.getenv("CELERY_BROKER_URL", "redis://redis:6379/0")
CELERY_RESULT_BACKEND = os.getenv("CELERY_RESULT_BACKEND", CELERY_BROKER_URL)

celery_app = Celery(
    "crypto_worker",
    broker=CELERY_BROKER_URL,
    backend=CELERY_RESULT_BACKEND,
)

celery_app.conf.beat_schedule = {
    "fetch-crypto-prices-every-minute": {
        "task": "app.worker.tasks.fetch_and_save_prices",
        "schedule": 60.0,
    },
}
celery_app.conf.timezone = "UTC"

async def _fetch_and_save() -> None:
    init_db()

    client = DeribitClient()
    tickers = ["btc_usd", "eth_usd"]
    results = await asyncio.gather(
        *(client.fetch_index_price(ticker) for ticker in tickers)
    )

    with SessionLocal() as db:
        for data in results:
            if not data:
                continue

            db.add(
                CurrencyPrice(
                    ticker=data["ticker"],
                    price=data["price"],
                    timestamp=data["timestamp"],
                )
            )
        db.commit()

@celery_app.task
def fetch_and_save_prices():
    asyncio.run(_fetch_and_save())
