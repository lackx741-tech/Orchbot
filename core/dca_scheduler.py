import asyncio
import logging
from datetime import datetime
from typing import Dict, List, Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from db.models import DCAPlan
from core.trading import TradingEngine

logger = logging.getLogger(__name__)


class DCAScheduler:
    def __init__(self, trading_engine: TradingEngine, check_interval: int = 60):
        self.trading_engine = trading_engine
        self.check_interval = check_interval
        self._running = False
        self._task: Optional[asyncio.Task] = None

    async def start(self):
        if self._running:
            return
        self._running = True
        self._task = asyncio.create_task(self._run())
        logger.info("DCA Scheduler started")

    async def stop(self):
        self._running = False
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
        logger.info("DCA Scheduler stopped")

    async def _run(self):
        while self._running:
            try:
                await self._process_dca_plans()
            except Exception as e:
                logger.error(f"Error in DCA scheduler: {e}")
            await asyncio.sleep(self.check_interval)

    async def _process_dca_plans(self):
        # This would query active DCA plans and execute them based on schedule
        # Implementation depends on your database session management
        logger.debug("Processing DCA plans...")
        pass

    async def execute_plan(
        self,
        session: AsyncSession,
        plan: DCAPlan,
        router_contract,
    ) -> bool:
        """Execute a single DCA purchase for a plan."""
        from config.chains import Chain

        try:
            tx_hash = await self.trading_engine.execute_dca_purchase(
                chain=Chain(plan.chain),
                user_address=plan.user_id,  # This should be wallet address
                token_in=plan.token_in,
                token_out=plan.token_out,
                amount=plan.amount_per_purchase,
                router=router_contract,
            )

            if tx_hash:
                plan.total_purchases += 1
                plan.last_executed_at = datetime.utcnow()

                # Check if plan is complete
                if plan.max_purchases and plan.total_purchases >= plan.max_purchases:
                    plan.status = "completed"

                await session.commit()
                logger.info(f"DCA purchase executed for plan {plan.id}")
                return True

        except Exception as e:
            logger.error(f"Failed to execute DCA plan {plan.id}: {e}")

        return False
