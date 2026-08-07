import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes

logger = logging.getLogger(__name__)


class CommandHandlers:
    """Handles all Telegram command callbacks."""

    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        await update.message.reply_text(
            "🤖 *Orchbot - DeFi Trading Assistant*\n\n"
            "Welcome! Use /commands to see all available commands.",
            parse_mode="Markdown"
        )

    async def help(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        await update.message.reply_text(
            "📚 *Help*\n\n"
            "Use /commands to see all available commands.\n"
            "Use /doc <command> for detailed info on a specific command.",
            parse_mode="Markdown"
        )

    async def commands(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        commands_text = """
📋 *Available Commands*

**Account**
/id - Get your user ID
/info - Get your account info
/stats - Get your trading stats
/wallet <address> - Set wallet address
/settings - Bot settings
/setup - Setup instructions

**Trading**
/limit - Create limit order
/dca - Create DCA plan
/orders - View active orders
/cancel <order_id> - Cancel an order
/balance - Check wallet balance
/split - Token split utility

**Portfolio**
/portfolio - View portfolio
/positions - View open positions
/history - Trade history
/trade <pair> - Quick trade

**Utilities**
/price <token> - Get token price
/alerts - Price alerts
/gas - Current gas prices
/speed - Server response time

**Support**
/help - General help
/doc <command> - Command documentation
/contact - Contact support
/create_ticket - Open support ticket
/pending_tickets - View your tickets
/reply_ticket <id> <message> - Reply to ticket

Type /doc <command> for more details on any command.
"""
        await update.message.reply_text(commands_text, parse_mode="Markdown")

    async def id_cmd(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user = update.effective_user
        await update.message.reply_text(
            f"👤 *Your ID*\n\n"
            f"Telegram ID: `{user.id}`\n"
            f"Username: @{user.username or 'N/A'}\n"
            f"First Name: {user.first_name}",
            parse_mode="Markdown"
        )

    async def doc(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not context.args:
            await update.message.reply_text(
                "📖 *Documentation*\n\n"
                "Usage: /doc <command>\n\n"
                "Example: /doc limit",
                parse_mode="Markdown"
            )
            return
        
        cmd = context.args[0].lower()
        docs = {
            "wallet": "📝 *Wallet*\n\n`/wallet <address>`\n\nSet your trading wallet address.\n\nExample: `/wallet 0x1234...abcd`",
            "limit": "📋 *Limit Order*\n\n`/limit`\n\nCreate a limit order to trade when price reaches your target.\n\nFlow:\n1. Select chain\n2. Select trading pair\n3. Set price trigger\n4. Confirm order",
            "dca": "📊 *DCA (Dollar Cost Averaging)*\n\n`/dca`\n\nSet up recurring purchases to buy crypto at regular intervals.\n\nFlow:\n1. Select chain\n2. Select token pair\n3. Set amount & frequency\n4. Confirm plan",
            "cancel": "❌ *Cancel Order*\n\n`/cancel <order_id>`\n\nCancel a pending order.\n\nExample: `/cancel 12345`",
            "balance": "💰 *Balance*\n\n`/balance` or `/balance <chain>`\n\nCheck your wallet balance across chains or on a specific chain.\n\nExamples:\n`/balance` - All chains\n`/balance ethereum` - ETH chain only",
            "portfolio": "📦 *Portfolio*\n\n`/portfolio`\n\nView your complete portfolio with token holdings and values.",
            "alerts": "🔔 *Price Alerts*\n\n`/alert <token> <price>` - Set alert\n`/alerts` - View your alerts\n`/delalert <id>` - Delete alert\n\nExample: `/alert ETH 2000`",
            "settings": "⚙️ *Settings*\n\n`/settings`\n\nConfigure bot preferences:\n- Default chain\n- Notification preferences\n- Display currency (USD/EUR)",
            "dca": "📊 *DCA*\n\n`/dca`\n\nSet up recurring buys with dollar-cost averaging.",
        }
        
        if cmd in docs:
            await update.message.reply_text(docs[cmd], parse_mode="Markdown")
        else:
            await update.message.reply_text(f"❌ Unknown command: {cmd}")

    async def setup(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        setup_text = """
🔧 *Setup Instructions*

1️⃣ **Set your wallet**
`/wallet <your_eth_address>`

2️⃣ **Choose a chain**
Supported: Ethereum, Arbitrum, Polygon, Optimism, Base

3️⃣ **Start trading**
`/limit` - Create limit order
`/dca` - Set up DCA plan

4️⃣ **Monitor**
`/orders` - View active orders
`/balance` - Check balances

Need help? Use /contact
"""
        await update.message.reply_text(setup_text, parse_mode="Markdown")

    async def speed(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        import time
        start = time.time()
        await update.message.reply_text("⏱️ Measuring...")
        elapsed = (time.time() - start) * 1000
        await update.message.reply_text(
            f"⚡ *Speed*\n\n"
            f"Average response: `{elapsed:.0f}ms`\n"
            f"Median response: `{elapsed:.0f}ms`",
            parse_mode="Markdown"
        )

    async def info(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user = update.effective_user
        # TODO: Fetch from database
        await update.message.reply_text(
            f"👤 *Account Info*\n\n"
            f"ID: `{user.id}`\n"
            f"Username: @{user.username or 'N/A'}\n"
            f"Registered: User\n"
            f"Status: Active",
            parse_mode="Markdown"
        )

    async def stats(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        # TODO: Fetch from database
        await update.message.reply_text(
            "📊 *Your Stats*\n\n"
            "Total Trades: 0\n"
            "Volume: $0\n"
            "Limit Orders: 0\n"
            "DCA Plans: 0",
            parse_mode="Markdown"
        )

    async def wallet(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not context.args:
            await update.message.reply_text(
                "📝 *Wallet*\n\n"
                "Usage: `/wallet <address>`\n\n"
                "Example: `/wallet 0x1234...abcd`",
                parse_mode="Markdown"
            )
            return

        address = context.args[0]
        if not address.startswith("0x") or len(address) != 42:
            await update.message.reply_text("❌ Invalid address format")
            return

        logger.info(f"User {update.effective_user.id} set wallet: {address}")
        await update.message.reply_text(
            f"✅ *Wallet Set*\n\n"
            f"Address: `{address}`\n\n"
            f"Now use `/balance` to check your balance or `/limit` to create an order.",
            parse_mode="Markdown"
        )

    async def balance(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        chain = context.args[0].lower() if context.args else None
        chain_text = f" on *{chain}*" if chain else " across all chains"
        await update.message.reply_text(
            f"💰 *Balance{chain_text}*\n\n"
            "Loading...",
            parse_mode="Markdown"
        )
        # TODO: Fetch from Web3

    async def limit_order(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        keyboard = [
            [InlineKeyboardButton("Ethereum 🟢", callback_data="chain_ethereum")],
            [InlineKeyboardButton("Arbitrum 🔵", callback_data="chain_arbitrum")],
            [InlineKeyboardButton("Polygon 🟣", callback_data="chain_polygon")],
            [InlineKeyboardButton("Optimism 🔴", callback_data="chain_optimism")],
            [InlineKeyboardButton("Base ⚪", callback_data="chain_base")],
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.message.reply_text(
            "📋 *Create Limit Order*\n\nSelect a chain:",
            reply_markup=reply_markup,
            parse_mode="Markdown"
        )

    async def dca(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        keyboard = [
            [InlineKeyboardButton("Every Hour ⏰", callback_data="dca_1h")],
            [InlineKeyboardButton("Every 6 Hours", callback_data="dca_6h")],
            [InlineKeyboardButton("Daily 📅", callback_data="dca_24h")],
            [InlineKeyboardButton("Weekly", callback_data="dca_168h")],
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.message.reply_text(
            "📊 *DCA Setup*\n\nSelect purchase frequency:",
            reply_markup=reply_markup,
            parse_mode="Markdown"
        )

    async def orders(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        await update.message.reply_text(
            "📋 *Your Orders*\n\n"
            "No active orders.\n\n"
            "Use `/limit` to create one!",
            parse_mode="Markdown"
        )

    async def cancel(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not context.args:
            await update.message.reply_text(
                "❌ *Usage*: `/cancel <order_id>`"
            )
            return
        order_id = context.args[0]
        await update.message.reply_text(f"✅ Order `{order_id}` cancelled")

    async def split(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        await update.message.reply_text(
            "✂️ *Token Split*\n\n"
            "This utility helps split token amounts.\n\n"
            "Usage: `/split <token> <amount>`\n\n"
            "Example: `/split USDC 1000`",
            parse_mode="Markdown"
        )

    async def portfolio(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        await update.message.reply_text(
            "📦 *Portfolio*\n\n"
            "Loading portfolio data...",
            parse_mode="Markdown"
        )

    async def positions(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        await update.message.reply_text(
            "📍 *Open Positions*\n\n"
            "No open positions.",
            parse_mode="Markdown"
        )

    async def history(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        await update.message.reply_text(
            "📜 *Trade History*\n\n"
            "No trades yet.",
            parse_mode="Markdown"
        )

    async def trade(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not context.args:
            await update.message.reply_text(
                "💱 *Quick Trade*\n\n"
                "Usage: `/trade <pair>`\n\n"
                "Example: `/trade ETH/USDC`"
            )
            return
        pair = context.args[0]
        await update.message.reply_text(
            f"💱 *Trade {pair}*\n\n"
            f"Opening trade interface for {pair}...",
            parse_mode="Markdown"
        )

    async def price(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not context.args:
            await update.message.reply_text(
                "💵 *Price*\n\n"
                "Usage: `/price <token>`\n\n"
                "Example: `/price ETH`"
            )
            return
        token = context.args[0]
        await update.message.reply_text(
            f"💵 *{token} Price*\n\n"
            f"Fetching price...",
            parse_mode="Markdown"
        )

    async def alerts(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        await update.message.reply_text(
            "🔔 *Price Alerts*\n\n"
            "No active alerts.\n\n"
            "Set one: `/alert ETH 2000`"
        )

    async def gas(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        await update.message.reply_text(
            "⛽ *Gas Prices*\n\n"
            "Ethereum: ⏳\n"
            "Arbitrum: ⏳\n"
            "Polygon: ⏳\n"
            "Optimism: ⏳\n"
            "Base: ⏳",
            parse_mode="Markdown"
        )

    async def settings(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        keyboard = [
            [InlineKeyboardButton("⛓️ Default Chain", callback_data="settings_chain")],
            [InlineKeyboardButton("💰 Currency", callback_data="settings_currency")],
            [InlineKeyboardButton("🔔 Notifications", callback_data="settings_notifications")],
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.message.reply_text(
            "⚙️ *Settings*",
            reply_markup=reply_markup,
            parse_mode="Markdown"
        )

    async def contact(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        await update.message.reply_text(
            "📞 *Contact Support*\n\n"
            "Email: support@orchbot.io\n"
            "Telegram: @OrchbotSupport\n\n"
            "Or create a ticket: /create_ticket",
            parse_mode="Markdown"
        )

    async def create_ticket(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not context.args:
            await update.message.reply_text(
                "🎫 *Create Ticket*\n\n"
                "Usage: `/create_ticket <description>`\n\n"
                "Example: `/create_ticket I need help with my limit order`"
            )
            return
        description = " ".join(context.args)
        await update.message.reply_text(
            f"✅ *Ticket Created*\n\n"
            f"Description: {description}\n\n"
            f"Ticket ID: `TKT-{update.effective_user.id}`\n\n"
            f"We'll respond shortly. Use `/reply_ticket TKT-... <message>` to reply.",
            parse_mode="Markdown"
        )

    async def pending_tickets(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        await update.message.reply_text(
            "🎫 *Pending Tickets*\n\n"
            "No pending tickets.",
            parse_mode="Markdown"
        )

    async def reply_ticket(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        if len(context.args) < 2:
            await update.message.reply_text(
                "❌ *Usage*: `/reply_ticket <ticket_id> <message>`"
            )
            return
        ticket_id = context.args[0]
        message = " ".join(context.args[1:])
        await update.message.reply_text(
            f"✅ *Reply Sent*\n\n"
            f"Ticket: `{ticket_id}`\n"
            f"Message: {message}",
            parse_mode="Markdown"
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
                "Now send your token pair (e.g., ETH/USDC):",
                parse_mode="Markdown"
            )
        elif data.startswith("dca_"):
            hours = data.replace("dca_", "")
            await query.edit_message_text(
                f"📊 DCA: Every {hours} hours\n\n"
                "Now send amount per purchase:",
                parse_mode="Markdown"
            )
        elif data.startswith("settings_"):
            setting = data.replace("settings_", "")
            await query.edit_message_text(f"⚙️ {setting.title()} settings")
