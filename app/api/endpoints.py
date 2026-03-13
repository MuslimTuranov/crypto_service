from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import desc
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.price import CurrencyPrice
from app.schemas.price import CurrencyPriceResponse

router = APIRouter(prefix="/api/v1/prices", tags=["Prices"])

@router.get("/", response_model=list[CurrencyPriceResponse])
def get_all_prices(
    ticker: str = Query(..., description="Ticker name, for example btc_usd"),
    db: Session = Depends(get_db),
):
    return (
        db.query(CurrencyPrice)
        .filter(CurrencyPrice.ticker == ticker.lower())
        .order_by(CurrencyPrice.timestamp.asc())
        .all()
    )

@router.get("/latest", response_model=CurrencyPriceResponse)
def get_latest_price(
    ticker: str = Query(..., description="Ticker name, for example btc_usd"),
    db: Session = Depends(get_db),
):
    price = (
        db.query(CurrencyPrice)
        .filter(CurrencyPrice.ticker == ticker.lower())
        .order_by(desc(CurrencyPrice.timestamp))
        .first()
    )
    if not price:
        raise HTTPException(status_code=404, detail="Data not found for this ticker")
    return price

@router.get("/filter", response_model=list[CurrencyPriceResponse])
def get_prices_by_date(
    ticker: str = Query(..., description="Ticker name, for example btc_usd"),
    start_ts: int = Query(..., description="Range start in UNIX timestamp"),
    end_ts: int = Query(..., description="Range end in UNIX timestamp"),
    db: Session = Depends(get_db),
):
    if start_ts > end_ts:
        raise HTTPException(
            status_code=400,
            detail="start_ts must be less than or equal to end_ts",
        )

    return (
        db.query(CurrencyPrice)
        .filter(
            CurrencyPrice.ticker == ticker.lower(),
            CurrencyPrice.timestamp >= start_ts,
            CurrencyPrice.timestamp <= end_ts,
        )
        .order_by(CurrencyPrice.timestamp.asc())
        .all()
    )
