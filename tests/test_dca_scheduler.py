import pytest
from unittest.mock import Mock, AsyncMock
from config.chains import Chain, ChainManager
from core.dca_scheduler import DCAScheduler


class TestDCAScheduler:
    @pytest.fixture
    def trading_engine(self):
        manager = ChainManager({})
        return Mock()

    @pytest.fixture
    def scheduler(self, trading_engine):
        return DCAScheduler(trading_engine, check_interval=1)

    @pytest.mark.asyncio
    async def test_start_scheduler(self, scheduler):
        await scheduler.start()
        assert scheduler._running is True
        await scheduler.stop()

    @pytest.mark.asyncio
    async def test_stop_scheduler(self, scheduler):
        await scheduler.start()
        await scheduler.stop()
        assert scheduler._running is False

    @pytest.mark.asyncio
    async def test_execute_plan_failure(self, scheduler, trading_engine):
        # Mock the trading engine to return None (failure)
        trading_engine.execute_dca_purchase = AsyncMock(return_value=None)
        
        mock_session = Mock()
        mock_plan = Mock()
        mock_plan.chain = "ethereum"
        mock_plan.user_id = "0x1234"
        mock_plan.token_in = "0xtoken1"
        mock_plan.token_out = "0xtoken2"
        mock_plan.amount_per_purchase = 100.0

        result = await scheduler.execute_plan(mock_session, mock_plan, Mock())
        assert result is False
