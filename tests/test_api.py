import os
from unittest.mock import MagicMock
from fastapi.testclient import TestClient
from app.core.database import get_db
from app.main import app
from app.models.price import CurrencyPrice

os.environ["SKIP_DB_INIT"] = "1"

client = TestClient(app)

def test_get_latest_price_success():
    mock_session = MagicMock()
    mock_price_record = CurrencyPrice(
        id=1,
        ticker="btc_usd",
        price=65000.50,
        timestamp=1700000000,
    )

    (
        mock_session.query.return_value
        .filter.return_value
        .order_by.return_value
        .first.return_value
    ) = mock_price_record

    app.dependency_overrides[get_db] = lambda: mock_session

    response = client.get("/api/v1/prices/latest?ticker=btc_usd")

    assert response.status_code == 200
    assert response.json() == {
        "id": 1,
        "ticker": "btc_usd",
        "price": 65000.5,
        "timestamp": 1700000000,
    }

    app.dependency_overrides.clear()


def test_get_latest_price_not_found():
    mock_session = MagicMock()
    (
        mock_session.query.return_value
        .filter.return_value
        .order_by.return_value
        .first.return_value
    ) = None

    app.dependency_overrides[get_db] = lambda: mock_session

    response = client.get("/api/v1/prices/latest?ticker=unknown_coin")

    assert response.status_code == 404
    assert response.json()["detail"] == "Data not found for this ticker"

    app.dependency_overrides.clear()


def test_get_prices_by_date_validates_range():
    mock_session = MagicMock()
    app.dependency_overrides[get_db] = lambda: mock_session

    response = client.get(
        "/api/v1/prices/filter?ticker=btc_usd&start_ts=20&end_ts=10"
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "start_ts must be less than or equal to end_ts"

    app.dependency_overrides.clear()
