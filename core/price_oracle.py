import logging
import httpx
from typing import Dict, Optional

logger = logging.getLogger(__name__)


class PriceOracle:
    def __init__(self, api_key: str = ""):
        self.api_key = api_key
        self.cache: Dict[str, tuple[float, float]] = {}  # (price, timestamp)

    async def get_price(self, token_address: str, vs_currency: str = "usd") -> Optional[float]:
        # Check cache (5 min TTL)
        cache_key = f"{token_address}_{vs_currency}"
        if cache_key in self.cache:
            price, timestamp = self.cache[cache_key]
            import time
            if time.time() - timestamp < 300:
                return price

        # Fetch from CoinGecko API (free tier)
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                # Note: For production, use a paid API or Web3 price feeds
                url = f"https://api.coingecko.com/api/v3/simple/token_price/ethereum"
                params = {
                    "contract_addresses": token_address,
                    "vs_currencies": vs_currency,
                }
                if self.api_key:
                    params["x_cg_demo_api_key"] = self.api_key

                response = await client.get(url, params=params)
                response.raise_for_status()
                data = response.json()

                if token_address in data:
                    price = data[token_address].get(vs_currency)
                    if price:
                        import time
                        self.cache[cache_key] = (price, time.time())
                        return price

        except Exception as e:
            logger.warning(f"Failed to fetch price for {token_address}: {e}")

        return None

    async def check_price_trigger(self, current_price: float, trigger_price: float, direction: str) -> bool:
        """
        Check if price trigger is met.
        direction: 'above' or 'below'
        """
        if direction == "above":
            return current_price >= trigger_price
        elif direction == "below":
            return current_price <= trigger_price
        return False
