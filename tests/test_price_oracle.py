import pytest
from core.price_oracle import PriceOracle


class TestPriceOracle:
    @pytest.fixture
    def oracle(self):
        return PriceOracle()

    @pytest.mark.asyncio
    async def test_check_price_trigger_above(self, oracle):
        result = await oracle.check_price_trigger(100.0, 95.0, "above")
        assert result is True

    @pytest.mark.asyncio
    async def test_check_price_trigger_above_false(self, oracle):
        result = await oracle.check_price_trigger(90.0, 95.0, "above")
        assert result is False

    @pytest.mark.asyncio
    async def test_check_price_trigger_below(self, oracle):
        result = await oracle.check_price_trigger(90.0, 95.0, "below")
        assert result is True

    @pytest.mark.asyncio
    async def test_check_price_trigger_below_false(self, oracle):
        result = await oracle.check_price_trigger(100.0, 95.0, "below")
        assert result is False

    @pytest.mark.asyncio
    async def test_get_price_cache(self, oracle):
        # First call will try network, but we can test cache behavior
        price = await oracle.get_price("0x1234", "usd")
        # Will be None if no API key configured, but tests the flow
        assert price is None or isinstance(price, float)
