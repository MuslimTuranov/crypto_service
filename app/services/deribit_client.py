import logging
import time
import aiohttp

logger = logging.getLogger(__name__)

class DeribitClient:
    BASE_URL = "https://www.deribit.com/api/v2/public/get_index_price"

    async def fetch_index_price(self, index_name: str) -> dict | None:
        async with aiohttp.ClientSession() as session:
            params = {"index_name": index_name}
            try:
                async with session.get(self.BASE_URL, params=params) as response:
                    response.raise_for_status()
                    data = await response.json()
            except aiohttp.ClientError as exc:
                logger.exception("Failed to fetch index price for %s", index_name, exc_info=exc)
                return None

        return {
            "ticker": index_name.lower(),
            "price": data["result"]["index_price"],
            "timestamp": int(time.time()),
        }
