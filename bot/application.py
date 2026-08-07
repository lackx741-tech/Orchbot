import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, filters

from config.settings import get_settings
from bot.handlers import CommandHandlers, CallbackHandlers

logger = logging.getLogger(__name__)


def create_app() -> Application:
    settings = get_settings()

    app = (
        Application.builder()
        .token(settings.telegram_bot_token)
        .read_timeout(30)
        .write_timeout(30)
        .build()
    )

    # Add handlers
    h = CommandHandlers()
    cb = CallbackHandlers()

    # Account commands
    app.add_handler(CommandHandler("start", h.start))
    app.add_handler(CommandHandler("menu", h.menu))
    app.add_handler(CommandHandler("help", h.help))
    app.add_handler(CommandHandler("commands", h.commands))
    app.add_handler(CommandHandler("id", h.id_cmd))
    app.add_handler(CommandHandler("info", h.info))
    app.add_handler(CommandHandler("stats", h.stats))
    app.add_handler(CommandHandler("setup", h.setup))
    app.add_handler(CommandHandler("doc", h.doc))
    app.add_handler(CommandHandler("speed", h.speed))

    # Wallet & Trading
    app.add_handler(CommandHandler("wallet", h.wallet))
    app.add_handler(CommandHandler("balance", h.balance))
    app.add_handler(CommandHandler("limit", h.limit_order))
    app.add_handler(CommandHandler("dca", h.dca))
    app.add_handler(CommandHandler("orders", h.orders))
    app.add_handler(CommandHandler("cancel", h.cancel))
    app.add_handler(CommandHandler("split", h.split))
    app.add_handler(CommandHandler("trade", h.trade))

    # Portfolio
    app.add_handler(CommandHandler("portfolio", h.portfolio))
    app.add_handler(CommandHandler("positions", h.positions))
    app.add_handler(CommandHandler("history", h.history))

    # Utilities
    app.add_handler(CommandHandler("price", h.price))
    app.add_handler(CommandHandler("alerts", h.alerts))
    app.add_handler(CommandHandler("gas", h.gas))

    # Settings
    app.add_handler(CommandHandler("settings", h.settings))

    # Support
    app.add_handler(CommandHandler("contact", h.contact))
    app.add_handler(CommandHandler("create_ticket", h.create_ticket))
    app.add_handler(CommandHandler("pending_tickets", h.pending_tickets))
    app.add_handler(CommandHandler("reply_ticket", h.reply_ticket))

    # Callback handlers for inline buttons
    app.add_handler(CallbackQueryHandler(cb.handle_callback))

    # Error handler
    app.add_error_handler(error_handler)

    return app


async def error_handler(update: object, context):
    logger.error(f"Exception while handling an update: {context.error}")
