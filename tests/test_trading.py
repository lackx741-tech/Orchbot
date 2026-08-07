import pytest
from unittest.mock import Mock, AsyncMock, MagicMock
from config.chains import Chain, ChainManager
from core.trading import TradingEngine


class TestTradingEngine:
    @pytest.fixture
    def chain_manager(self):
        return ChainManager({})

    @pytest.fixture
    def trading_engine(self, chain_manager):
        return TradingEngine(chain_manager)

    def test_get_web3_returns_none_for_unconfigured_chain(self, trading_engine):
        result = trading_engine.get_web3(Chain.ETHEREUM)
        assert result is None

    def test_is_connected_false_for_unconfigured_chain(self, trading_engine):
        assert trading_engine.is_connected(Chain.ETHEREUM) is False

    @pytest.mark.asyncio
    async def test_execute_limit_order_no_connection(self, trading_engine):
        result = await trading_engine.execute_limit_order(
            chain=Chain.ETHEREUM,
            user_address="0x1234",
            token_in="0x1234",
            token_out="0x5678",
            amount_in=1.0,
            router=Mock(),
        )
        assert result is None

    @pytest.mark.asyncio
    async def test_check_order_status_no_connection(self, trading_engine):
        result = await trading_engine.check_order_status(Chain.ETHEREUM, "0xtxhash")
        assert result["status"] == "error"
