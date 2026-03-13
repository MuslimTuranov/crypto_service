from sqlalchemy import Column, Integer, String, Float
from app.core.database import Base

class CurrencyPrice(Base):
    __tablename__ = "currency_prices"

    id = Column(Integer, primary_key=True, index=True)
    ticker = Column(String, index=True, nullable=False)
    price = Column(Float, nullable=False)
    timestamp = Column(Integer, index=True, nullable=False)