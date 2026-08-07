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
    command_handlers = CommandHandlers()
    callback_handlers = CallbackHandlers()

    app.add_handler(CommandHandler("start", command_handlers.start))
    app.add_handler(CommandHandler("help", command_handlers.help))
    app.add_handler(CommandHandler("wallet", command_handlers.wallet))
    app.add_handler(CommandHandler("limit", command_handlers.limit_order))
    app.add_handler(CommandHandler("dca", command_handlers.dca))
    app.add_handler(CommandHandler("orders", command_handlers.orders))
    app.add_handler(CommandHandler("cancel", command_handlers.cancel))
    app.add_handler(CommandHandler("settings", command_handlers.settings))
    
    # Callback handlers for inline buttons
    app.add_handler(CallbackQueryHandler(callback_handlers.handle_callback))

    # Error handler
    app.add_error_handler(error_handler)

    return app


async def error_handler(update: object, context):
    logger.error(f"Exception while handling an update: {context.error}")
