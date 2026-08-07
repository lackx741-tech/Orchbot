import asyncio
import logging
import sys

from dotenv import load_dotenv

from config.settings import get_settings
from config.chains import Chain, ChainManager
from db.database import get_database
from core.trading import TradingEngine
from core.dca_scheduler import DCAScheduler
from bot.application import create_app

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
    ],
)
logger = logging.getLogger(__name__)


async def initialize_services():
    """Initialize all services."""
    settings = get_settings()

    # Initialize database
    db = get_database(settings.database_url)
    await db.create_tables()
    logger.info("Database initialized")

    # Initialize chain manager
    rpc_urls = {
        Chain.ETHEREUM: settings.ethereum_rpc_url,
        Chain.ARBITRUM: settings.arbitrum_rpc_url,
        Chain.POLYGON: settings.polygon_rpc_url,
        Chain.OPTIMISM: settings.optimism_rpc_url,
        Chain.BASE: settings.base_rpc_url,
    }
    chain_manager = ChainManager(rpc_urls)
    logger.info("Chain manager initialized")

    # Initialize trading engine
    trading_engine = TradingEngine(chain_manager)
    logger.info("Trading engine initialized")

    # Initialize DCA scheduler
    dca_scheduler = DCAScheduler(
        trading_engine,
        check_interval=settings.dca_check_interval_seconds
    )
    await dca_scheduler.start()
    logger.info("DCA scheduler started")

    return db, chain_manager, trading_engine, dca_scheduler


async def main():
    """Main entry point."""
    logger.info("Starting Orchbot...")

    # Initialize services
    services = await initialize_services()
    db, chain_manager, trading_engine, dca_scheduler = services

    # Create and run bot
    app = create_app()

    try:
        logger.info("Bot is starting...")
        await app.run_polling(drop_pending_updates=True)
    finally:
        # Cleanup
        await dca_scheduler.stop()
        logger.info("Orchbot stopped")


if __name__ == "__main__":
    asyncio.run(main())
