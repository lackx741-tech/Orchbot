import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes

logger = logging.getLogger(__name__)


class CommandHandlers:
    """Handles all Telegram command callbacks."""

    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        welcome = """
🤖 *Orchbot - DeFi Trading Assistant*

Welcome! I help you manage decentralized trading:
• 🏦 Limit Orders - Trade at your preferred price
• 📊 DCA - Dollar-cost average your investments
• ⛓️ Multi-chain - Ethereum, Arbitrum, Polygon & more

*Commands:*
/wallet - Set your wallet address
/limit - Create a limit order
/dca - Set up DCA plan
/orders - View your orders
/settings - Configure preferences
/help - Get help

_Connect your wallet to get started!_
"""
        await update.message.reply_text(welcome, parse_mode="Markdown")

    async def help(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        help_text = """
📚 *Help & Commands*

*Wallet*
`/wallet <address>` - Set your wallet address

*Limit Orders*
`/limit` - Start limit order wizard
`/orders` - View active orders

*DCA*
`/dca` - Create DCA plan
`/cancel <order_id>` - Cancel an order

*Settings*
`/settings` - Configure bot settings

*Supported Chains:*
• Ethereum (ETH)
• Arbitrum (ARB)
• Optimism (OP)
• Polygon (MATIC)
• Base (BASE)

_Need more help? Contact support._
"""
        await update.message.reply_text(help_text, parse_mode="Markdown")

    async def wallet(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not context.args:
            await update.message.reply_text(
                "📝 *Set Wallet Address*\n\n"
                "Usage: `/wallet <address>`\n\n"
                "Example: `/wallet 0x1234...`",
                parse_mode="Markdown",
            )
            return

        address = context.args[0]
        # Validate address format (basic check)
        if not address.startswith("0x") or len(address) != 42:
            await update.message.reply_text("❌ Invalid wallet address format")
            return

        # TODO: Save to database
        logger.info(f"User {update.effective_user.id} set wallet: {address}")
        await update.message.reply_text(
            f"✅ Wallet address saved!\n\n"
            f"Address: `{address}`",
            parse_mode="Markdown",
        )

    async def limit_order(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        keyboard = [
            [InlineKeyboardButton("Ethereum", callback_data="chain_ethereum")],
            [InlineKeyboardButton("Arbitrum", callback_data="chain_arbitrum")],
            [InlineKeyboardButton("Polygon", callback_data="chain_polygon")],
            [InlineKeyboardButton("Optimism", callback_data="chain_optimism")],
            [InlineKeyboardButton("Base", callback_data="chain_base")],
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)

        await update.message.reply_text(
            "📋 *Create Limit Order*\n\n"
            "Select a chain:",
            reply_markup=reply_markup,
            parse_mode="Markdown",
        )

    async def dca(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        keyboard = [
            [InlineKeyboardButton("Every Hour", callback_data="dca_1h")],
            [InlineKeyboardButton("Every 6 Hours", callback_data="dca_6h")],
            [InlineKeyboardButton("Daily", callback_data="dca_24h")],
            [InlineKeyboardButton("Weekly", callback_data="dca_168h")],
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)

        await update.message.reply_text(
            "📊 *DCA Setup*\n\n"
            "Select purchase frequency:",
            reply_markup=reply_markup,
            parse_mode="Markdown",
        )

    async def orders(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        # TODO: Fetch from database
        await update.message.reply_text(
            "📋 *Your Orders*\n\n"
            "No active orders yet.\n"
            "Use /limit to create one!",
            parse_mode="Markdown",
        )

    async def cancel(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not context.args:
            await update.message.reply_text(
                "❌ Usage: `/cancel <order_id>`"
            )
            return

        order_id = context.args[0]
        # TODO: Cancel order in database
        await update.message.reply_text(f"✅ Order {order_id} cancelled")

    async def settings(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        keyboard = [
            [InlineKeyboardButton("🔔 Notifications", callback_data="settings_notifications")],
            [InlineKeyboardButton("⛓️ Default Chain", callback_data="settings_chain")],
            [InlineKeyboardButton("💰 Currency", callback_data="settings_currency")],
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)

        await update.message.reply_text(
            "⚙️ *Settings*",
            reply_markup=reply_markup,
            parse_mode="Markdown",
        )


class CallbackHandlers:
    """Handles inline button callbacks."""

    async def handle_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        query = update.callback_query
        await query.answer()

        data = query.data

        if data.startswith("chain_"):
            chain = data.replace("chain_", "")
            await query.edit_message_text(
                f"⛓️ Selected: *{chain.title()}*\n\n"
                "Now enter token pair (e.g., ETH/USDC):",
                parse_mode="Markdown",
            )

        elif data.startswith("dca_"):
            hours = data.replace("dca_", "")
            await query.edit_message_text(
                f"📊 DCA set to: *{hours}*\n\n"
                "Enter amount per purchase:",
                parse_mode="Markdown",
            )

        elif data.startswith("settings_"):
            setting = data.replace("settings_", "")
            await query.edit_message_text(f"⚙️ {setting.title()} settings")
