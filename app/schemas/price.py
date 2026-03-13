from pydantic import BaseModel, ConfigDict

class CurrencyPriceBase(BaseModel):
    ticker: str
    price: float
    timestamp: int

class CurrencyPriceResponse(CurrencyPriceBase):
    id: int

    model_config = ConfigDict(from_attributes=True)