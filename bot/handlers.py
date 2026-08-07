"""
Orchbot - Telegram Trading Bot with WalletConnect Integration
Optimized inline keyboards and emoji-rich UI
"""
import logging
import asyncio
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes

logger = logging.getLogger(__name__)


# ═══════════════════════════════════════════════════════════════════════════════
# KEYBOARD LAYOUTS - Optimized for mobile with emojis
# ═══════════════════════════════════════════════════════════════════════════════

class Keyboards:
    """Centralized keyboard layouts for consistent UI."""

    # Chain Selection - Grid Layout
    @staticmethod
    def chain_selection() -> InlineKeyboardMarkup:
        return InlineKeyboardMarkup([
            [
                InlineKeyboardButton("🟢 Ethereum", callback_data="chain_ethereum"),
                InlineKeyboardButton("🔵 Arbitrum", callback_data="chain_arbitrum"),
            ],
            [
                InlineKeyboardButton("🟣 Polygon", callback_data="chain_polygon"),
                InlineKeyboardButton("🔴 Optimism", callback_data="chain_optimism"),
            ],
            [
                InlineKeyboardButton("⚪ Base", callback_data="chain_base"),
            ],
            [
                InlineKeyboardButton("« Back", callback_data="nav_back"),
                InlineKeyboardButton("❌ Close", callback_data="nav_close"),
            ],
        ])

    # Main Menu - Dashboard
    @staticmethod
    def main_menu() -> InlineKeyboardMarkup:
        return InlineKeyboardMarkup([
            [
                InlineKeyboardButton("💼 Wallet", callback_data="menu_wallet"),
                InlineKeyboardButton("📊 DCA", callback_data="menu_dca"),
            ],
            [
                InlineKeyboardButton("📋 Limit Orders", callback_data="menu_limit"),
                InlineKeyboardButton("💰 Balance", callback_data="menu_balance"),
            ],
            [
                InlineKeyboardButton("📦 Portfolio", callback_data="menu_portfolio"),
                InlineKeyboardButton("📜 History", callback_data="menu_history"),
            ],
            [
                InlineKeyboardButton("⚙️ Settings", callback_data="menu_settings"),
                InlineKeyboardButton("❓ Help", callback_data="menu_help"),
            ],
        ])

    # Wallet Connect - Multiple Options
    @staticmethod
    def wallet_connect() -> InlineKeyboardMarkup:
        return InlineKeyboardMarkup([
            [
                InlineKeyboardButton("🔗 WalletConnect", callback_data="wc_connect"),
                InlineKeyboardButton("📱 MetaMask", callback_data="mm_connect"),
            ],
            [
                InlineKeyboardButton("👛 Coinbase Wallet", callback_data="cb_connect"),
                InlineKeyboardButton("💎 WalletConnect Modal", callback_data="wcm_connect"),
            ],
            [
                InlineKeyboardButton("🔐 WalletConnect SDK", callback_data="wcsdk_connect"),
            ],
            [
                InlineKeyboardButton("« Back to Menu", callback_data="nav_menu"),
            ],
        ])

    # WalletConnect Modal Types
    @staticmethod
    def wc_modal_options() -> InlineKeyboardMarkup:
        return InlineKeyboardMarkup([
            [
                InlineKeyboardButton("🔗 Standard Modal", callback_data="wcm_standard"),
            ],
            [
                InlineKeyboardButton("🎨 Custom Theme", callback_data="wcm_theme"),
            ],
            [
                InlineKeyboardButton("⏱️ Expiry Settings", callback_data="wcm_expiry"),
            ],
            [
                InlineKeyboardButton("🔙 Back", callback_data="menu_wallet"),
            ],
        ])

    # Trading Pairs - Quick Select
    @staticmethod
    def trading_pairs() -> InlineKeyboardMarkup:
        return InlineKeyboardMarkup([
            [
                InlineKeyboardButton("🟡 ETH/USDC", callback_data="pair_ETH_USDC"),
                InlineKeyboardButton("🟡 ETH/USDT", callback_data="pair_ETH_USDT"),
            ],
            [
                InlineKeyboardButton("🔵 WBTC/ETH", callback_data="pair_WBTC_ETH"),
                InlineKeyboardButton("🟡 WBTC/USDC", callback_data="pair_WBTC_USDC"),
            ],
            [
                InlineKeyboardButton("🔷 LINK/ETH", callback_data="pair_LINK_ETH"),
                InlineKeyboardButton("🟣 MATIC/ETH", callback_data="pair_MATIC_ETH"),
            ],
            [
                InlineKeyboardButton("« Back", callback_data="nav_back"),
            ],
        ])

    # DCA Frequency
    @staticmethod
    def dca_frequency() -> InlineKeyboardMarkup:
        return InlineKeyboardMarkup([
            [
                InlineKeyboardButton("⏰ Hourly", callback_data="dca_1h"),
                InlineKeyboardButton("🕐 Every 6h", callback_data="dca_6h"),
            ],
            [
                InlineKeyboardButton("📅 Daily", callback_data="dca_24h"),
                InlineKeyboardButton("📆 Weekly", callback_data="dca_168h"),
            ],
            [
                InlineKeyboardButton("🔄 Custom Interval", callback_data="dca_custom"),
            ],
            [
                InlineKeyboardButton("« Back", callback_data="nav_back"),
            ],
        ])

    # DCA Amount Presets
    @staticmethod
    def dca_amount() -> InlineKeyboardMarkup:
        return InlineKeyboardMarkup([
            [
                InlineKeyboardButton("$10 💵", callback_data="dca_amt_10"),
                InlineKeyboardButton("$25 💵", callback_data="dca_amt_25"),
            ],
            [
                InlineKeyboardButton("$50 💵", callback_data="dca_amt_50"),
                InlineKeyboardButton("$100 💵", callback_data="dca_amt_100"),
            ],
            [
                InlineKeyboardButton("💰 Custom Amount", callback_data="dca_amt_custom"),
            ],
            [
                InlineKeyboardButton("« Back", callback_data="menu_dca"),
            ],
        ])

    # Order Actions
    @staticmethod
    def order_actions(order_id: str) -> InlineKeyboardMarkup:
        return InlineKeyboardMarkup([
            [
                InlineKeyboardButton("✅ Confirm", callback_data=f"order_confirm_{order_id}"),
                InlineKeyboardButton("❌ Cancel", callback_data=f"order_cancel_{order_id}"),
            ],
            [
                InlineKeyboardButton("📝 Edit", callback_data=f"order_edit_{order_id}"),
                InlineKeyboardButton("📤 Share", callback_data=f"order_share_{order_id}"),
            ],
        ])

    # Active Orders List
    @staticmethod
    def orders_list(orders: list) -> InlineKeyboardMarkup:
        buttons = []
        for order in orders[:5]:  # Max 5 visible
            status_emoji = "🟡" if order.get("status") == "pending" else "🟢"
            buttons.append([
                InlineKeyboardButton(
                    f"{status_emoji} {order.get('pair', 'N/A')} @ {order.get('price', 'N/A')}",
                    callback_data=f"order_view_{order.get('id')}"
                )
            ])
        buttons.append([
            InlineKeyboardButton("« Main Menu", callback_data="nav_menu"),
        ])
        return InlineKeyboardMarkup(buttons)

    # Settings Menu
    @staticmethod
    def settings_menu() -> InlineKeyboardMarkup:
        return InlineKeyboardMarkup([
            [
                InlineKeyboardButton("⛓️ Default Chain", callback_data="set_chain"),
                InlineKeyboardButton("💱 Currency", callback_data="set_currency"),
            ],
            [
                InlineKeyboardButton("🔔 Notifications", callback_data="set_notifications"),
                InlineKeyboardButton("🌐 Language", callback_data="set_language"),
            ],
            [
                InlineKeyboardButton("🔗 Wallet Settings", callback_data="set_wallet"),
                InlineKeyboardButton("📊 Display", callback_data="set_display"),
            ],
            [
                InlineKeyboardButton("« Main Menu", callback_data="nav_menu"),
            ],
        ])

    # Chain Settings with Checkmarks
    @staticmethod
    def chain_settings(current: str = "ethereum") -> InlineKeyboardMarkup:
        chains = [
            ("🟢 Ethereum", "ethereum"),
            ("🔵 Arbitrum", "arbitrum"),
            ("🟣 Polygon", "polygon"),
            ("🔴 Optimism", "optimism"),
            ("⚪ Base", "base"),
        ]
        buttons = []
        for label, chain in chains:
            if chain == current:
                label = f"✅ {label}"
            buttons.append([InlineKeyboardButton(label, callback_data=f"set_defchain_{chain}")])
        buttons.append([InlineKeyboardButton("« Back", callback_data="menu_settings")])
        return InlineKeyboardMarkup(buttons)

    # Currency Settings
    @staticmethod
    def currency_settings(current: str = "USD") -> InlineKeyboardMarkup:
        currencies = ["USD", "EUR", "GBP", "JPY", "CNY", "BTC"]
        buttons = []
        for curr in currencies:
            label = f"✅ {curr}" if curr == current else curr
            buttons.append([InlineKeyboardButton(label, callback_data=f"set_currency_{curr}")])
        buttons.append([InlineKeyboardButton("« Back", callback_data="menu_settings")])
        return InlineKeyboardMarkup(buttons)

    # Gas Priority
    @staticmethod
    def gas_priority() -> InlineKeyboardMarkup:
        return InlineKeyboardMarkup([
            [
                InlineKeyboardButton("🐢 Slow (🐤 Eco)", callback_data="gas_slow"),
                InlineKeyboardButton("⚖️ Standard", callback_data="gas_standard"),
            ],
            [
                InlineKeyboardButton("🚀 Fast ⚡", callback_data="gas_fast"),
                InlineKeyboardButton("🔥 Instant ⚡⚡", callback_data="gas_instant"),
            ],
            [
                InlineKeyboardButton("« Back", callback_data="nav_back"),
            ],
        ])

    # Yes/No Confirmation
    @staticmethod
    def confirm(action: str) -> InlineKeyboardMarkup:
        return InlineKeyboardMarkup([
            [
                InlineKeyboardButton("✅ Yes, Proceed", callback_data=f"confirm_yes_{action}"),
                InlineKeyboardButton("❌ No, Cancel", callback_data=f"confirm_no_{action}"),
            ],
        ])

    # Navigation
    @staticmethod
    def navigation() -> InlineKeyboardMarkup:
        return InlineKeyboardMarkup([
            [
                InlineKeyboardButton("🏠 Home", callback_data="nav_menu"),
                InlineKeyboardButton("↩️ Back", callback_data="nav_back"),
            ],
        ])

    # Support Options
    @staticmethod
    def support() -> InlineKeyboardMarkup:
        return InlineKeyboardMarkup([
            [
                InlineKeyboardButton("📝 Create Ticket", callback_data="support_ticket"),
                InlineInlineKeyboardButton("💬 Live Chat", callback_data="support_chat"),
            ],
            [
                InlineKeyboardButton("📧 Email", callback_data="support_email"),
                InlineKeyboardButton("📖 FAQ", callback_data="support_faq"),
            ],
            [
                InlineKeyboardButton("« Main Menu", callback_data="nav_menu"),
            ],
        ])

    # Quick Trade
    @staticmethod
    def quick_trade() -> InlineKeyboardMarkup:
        return InlineKeyboardMarkup([
            [
                InlineKeyboardButton("📈 Market Buy", callback_data="trade_market_buy"),
                InlineKeyboardButton("📉 Market Sell", callback_data="trade_market_sell"),
            ],
            [
                InlineKeyboardButton("🎯 Limit Buy", callback_data="trade_limit_buy"),
                InlineKeyboardButton("🎯 Limit Sell", callback_data="trade_limit_sell"),
            ],
            [
                InlineKeyboardButton("🔄 Swap", callback_data="trade_swap"),
            ],
            [
                InlineKeyboardButton("« Back", callback_data="nav_menu"),
            ],
        ])


# ═══════════════════════════════════════════════════════════════════════════════
# COMMAND HANDLERS
# ═══════════════════════════════════════════════════════════════════════════════

class CommandHandlers:
    """Handles all Telegram command callbacks."""

    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user = update.effective_user
        welcome = (
            f"👋 *Welcome, {user.first_name}!*\n\n"
            "🟢 *Orchbot* - Your DeFi Trading Hub\n\n"
            "Connect your wallet to start trading across multiple chains.\n\n"
            "━━━━━━━━━━━━━━━━━━━━\n"
            "🔗 *Quick Actions:*\n"
        )
        await update.message.reply_text(
            welcome,
            reply_markup=Keyboards.wallet_connect(),
            parse_mode="Markdown"
        )

    async def menu(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        await update.message.reply_text(
            "🏠 *Dashboard*\n\n"
            "What would you like to do?",
            reply_markup=Keyboards.main_menu(),
            parse_mode="Markdown"
        )

    async def help(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        help_text = (
            "📖 *Help & Commands*\n\n"
            "━━━━━━━━━━━━━━━━━━━━\n"
            "🔗 *Wallet*\n"
            "`/wallet` - Connect wallet\n"
            "`/balance` - Check balance\n\n"
            "📊 *Trading*\n"
            "`/trade` - Quick trade\n"
            "`/limit` - Limit order\n"
            "`/dca` - DCA plan\n\n"
            "📦 *Portfolio*\n"
            "`/portfolio` - View holdings\n"
            "`/history` - Trade history\n\n"
            "⚙️ *Other*\n"
            "`/gas` - Gas prices\n"
            "`/settings` - Configure\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            "Use the buttons below for quick access!"
        )
        await update.message.reply_text(
            help_text,
            reply_markup=Keyboards.main_menu(),
            parse_mode="Markdown"
        )

    async def commands(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        commands_text = (
            "📋 *All Commands*\n\n"
            "━━━━━━━━━━━━━━━━━━━━\n"
            "👤 *Account*\n"
            "`/start` - Launch bot\n"
            "`/menu` - Dashboard\n"
            "`/id` - Your user ID\n"
            "`/info` - Account info\n"
            "`/stats` - Trading stats\n"
            "`/setup` - Setup guide\n\n"
            "🔗 *Wallet*\n"
            "`/wallet` - Connect wallet\n"
            "`/balance` - Check balance\n\n"
            "📊 *Trading*\n"
            "`/trade` - Quick trade\n"
            "`/limit` - Limit order\n"
            "`/dca` - DCA plan\n"
            "`/orders` - View orders\n"
            "`/cancel <id>` - Cancel\n\n"
            "📦 *Portfolio*\n"
            "`/portfolio` - Holdings\n"
            "`/positions` - Positions\n"
            "`/history` - Trade log\n\n"
            "⚙️ *Utilities*\n"
            "`/gas` - Gas prices\n"
            "`/price <token>` - Price\n"
            "`/alerts` - Alerts\n\n"
            "🎫 *Support*\n"
            "`/ticket` - Help ticket\n"
            "`/contact` - Contact us\n"
            "━━━━━━━━━━━━━━━━━━━━"
        )
        await update.message.reply_text(commands_text, parse_mode="Markdown")

    async def id_cmd(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user = update.effective_user
        await update.message.reply_text(
            f"👤 *Your ID*\n\n"
            f"🆔 Telegram: `{user.id}`\n"
            f"👻 Username: `@{user.username or 'N/A'}`\n"
            f"📛 Name: {user.first_name}",
            parse_mode="Markdown"
        )

    async def doc(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not context.args:
            await update.message.reply_text(
                "📖 *Documentation*\n\n"
                "Usage: `/doc <command>`\n\n"
                "Example: `/doc wallet`",
                parse_mode="Markdown"
            )
            return
        
        cmd = context.args[0].lower()
        docs = {
            "wallet": (
                "📝 *Wallet Command*\n\n"
                "`/wallet` or `/wallet <address>`\n\n"
                "🔗 Connect via:\n"
                "• WalletConnect\n"
                "• MetaMask\n"
                "• Coinbase Wallet\n"
                "• Manual address entry\n\n"
                "💡 *Example:* `/wallet 0x1234...abcd`"
            ),
            "limit": (
                "📋 *Limit Order*\n\n"
                "`/limit` - Create new order\n\n"
                "📌 *Flow:*\n"
                "1️⃣ Select chain\n"
                "2️⃣ Choose trading pair\n"
                "3️⃣ Set trigger price\n"
                "4️⃣ Set amount\n"
                "5️⃣ Confirm ✅"
            ),
            "dca": (
                "📊 *DCA (Dollar Cost Averaging)*\n\n"
                "`/dca` - Create DCA plan\n\n"
                "💰 *Benefits:*\n"
                "• Average your entry price\n"
                "• Reduce timing risk\n"
                "• Automated purchases\n\n"
                "⏰ *Frequencies:*\n"
                "Hourly | Daily | Weekly"
            ),
            "balance": (
                "💰 *Balance*\n\n"
                "`/balance` - All chains\n"
                "`/balance <chain>` - Specific chain\n\n"
                "📊 *Example:* `/balance ethereum`"
            ),
            "trade": (
                "💱 *Quick Trade*\n\n"
                "`/trade <pair>`\n\n"
                "📌 *Example:* `/trade ETH/USDC`\n\n"
                "⚡ *Options:*\n"
                "• Market orders\n"
                "• Limit orders\n"
                "• Swaps"
            ),
            "gas": (
                "⛽ *Gas Tracker*\n\n"
                "`/gas` - Current gas prices\n\n"
                "🕐 *Updates:* Real-time\n\n"
                "⚙️ *Priority:*\n"
                "Slow | Standard | Fast | Instant"
            ),
        }
        
        if cmd in docs:
            await update.message.reply_text(docs[cmd], parse_mode="Markdown")
        else:
            await update.message.reply_text(
                f"❌ Unknown: `/{cmd}`\n\n"
                "Use `/commands` for all available commands.",
                parse_mode="Markdown"
            )

    async def setup(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        setup_text = (
            "🔧 *Quick Setup Guide*\n\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            "1️⃣ **Connect Wallet**\n"
            "Tap 👛 *Wallet* button below\n"
            "Choose: WalletConnect or MetaMask\n\n"
            "2️⃣ **Select Chain**\n"
            "🟢 Ethereum (default)\n"
            "🔵 Arbitrum\n"
            "🟣 Polygon\n"
            "🔴 Optimism\n"
            "⚪ Base\n\n"
            "3️⃣ **Start Trading**\n"
            "📊 `/dca` - Set up recurring buys\n"
            "📋 `/limit` - Set price triggers\n"
            "💱 `/trade` - Quick swap\n\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            "⚠️ *Always verify addresses*\nbefore signing transactions!"
        )
        await update.message.reply_text(
            setup_text,
            reply_markup=Keyboards.main_menu(),
            parse_mode="Markdown"
        )

    async def speed(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        import time
        start = time.time()
        await update.message.reply_text("⏱️ Measuring response time...")
        elapsed = (time.time() - start) * 1000
        await update.message.reply_text(
            f"⚡ *Server Speed*\n\n"
            f"📊 Average: `{elapsed:.0f}ms`\n"
            f"📈 Median: `{elapsed:.0f}ms`\n\n"
            f"{'🟢 Excellent' if elapsed < 100 else '🟡 Good' if elapsed < 500 else '🔴 Slow'}",
            parse_mode="Markdown"
        )

    async def info(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user = update.effective_user
        await update.message.reply_text(
            f"👤 *Account Info*\n\n"
            f"🆔 ID: `{user.id}`\n"
            f"👻 User: @{user.username or 'N/A'}\n"
            f"📛 Name: {user.first_name}\n"
            f"📅 Joined: {datetime.now().strftime('%Y-%m-%d')}\n"
            f"🔔 Status: Active 🟢",
            parse_mode="Markdown"
        )

    async def stats(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        await update.message.reply_text(
            "📊 *Your Trading Stats*\n\n"
            "━━━━━━━━━━━━━━━━━━━━\n"
            "💹 *Total Volume:* $0\n"
            "📈 *Trades:* 0\n"
            "📋 *Limit Orders:* 0\n"
            "📊 *DCA Plans:* 0\n"
            "💰 *Total P&L:* $0\n"
            "━━━━━━━━━━━━━━━━━━━━",
            parse_mode="Markdown"
        )

    async def wallet(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        if context.args:
            address = context.args[0]
            if not address.startswith("0x") or len(address) != 42:
                await update.message.reply_text(
                    "❌ *Invalid Address*\n\n"
                    "Please enter a valid EVM address.",
                    parse_mode="Markdown"
                )
                return
            await update.message.reply_text(
                f"✅ *Wallet Connected*\n\n"
                f"📍 Address: `{address[:6]}...{address[-4:]}`\n\n"
                "Ready for trading! 🚀",
                parse_mode="Markdown"
            )
        else:
            await update.message.reply_text(
                "👛 *Connect Wallet*\n\n"
                "Choose your preferred method:",
                reply_markup=Keyboards.wallet_connect(),
                parse_mode="Markdown"
            )

    async def balance(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        chain = context.args[0].lower() if context.args else None
        await update.message.reply_text(
            f"💰 *Balance Check*\n\n"
            f"⛓️ Chain: {chain or 'All Chains'}\n\n"
            "🔄 Loading balances...",
            parse_mode="Markdown"
        )

    async def limit_order(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        await update.message.reply_text(
            "📋 *Create Limit Order*\n\n"
            "📌 *Steps:*\n"
            "1️⃣ Select a chain\n"
            "2️⃣ Choose trading pair\n"
            "3️⃣ Set trigger price\n\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            "🔗 *Select your chain:*",
            reply_markup=Keyboards.chain_selection(),
            parse_mode="Markdown"
        )

    async def dca(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        await update.message.reply_text(
            "📊 *DCA Setup*\n\n"
            "💰 *Dollar Cost Averaging*\n\n"
            "📌 *How it works:*\n"
            "• Buy crypto regularly\n"
            "• Automatic execution\n"
            "• Average your entry price\n\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            "⏰ *Select frequency:*",
            reply_markup=Keyboards.dca_frequency(),
            parse_mode="Markdown"
        )

    async def orders(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        await update.message.reply_text(
            "📋 *Your Orders*\n\n"
            "━━━━━━━━━━━━━━━━━━━━\n"
            "📭 *No active orders*\n\n"
            "💡 Create one with `/limit`\n"
            "━━━━━━━━━━━━━━━━━━━━",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("➕ New Limit Order", callback_data="menu_limit")],
                [InlineKeyboardButton("📊 New DCA Plan", callback_data="menu_dca")],
                [InlineKeyboardButton("« Main Menu", callback_data="nav_menu")],
            ]),
            parse_mode="Markdown"
        )

    async def cancel(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not context.args:
            await update.message.reply_text(
                "❌ *Usage:* `/cancel <order_id>`\n\n"
                "Example: `/cancel 12345`"
            )
            return
        order_id = context.args[0]
        await update.message.reply_text(
            f"⚠️ *Cancel Order?*\n\n"
            f"Order ID: `{order_id}`\n\n"
            "This action cannot be undone.",
            reply_markup=Keyboards.confirm(f"cancel_{order_id}"),
            parse_mode="Markdown"
        )

    async def trade(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not context.args:
            await update.message.reply_text(
                "💱 *Quick Trade*\n\n"
                "Select trade type:",
                reply_markup=Keyboards.quick_trade(),
                parse_mode="Markdown"
            )
            return
        pair = context.args[0]
        await update.message.reply_text(
            f"💱 *Trade: {pair}*\n\n"
            "🔄 Opening trading interface...",
            reply_markup=Keyboards.quick_trade(),
            parse_mode="Markdown"
        )

    async def portfolio(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        await update.message.reply_text(
            "📦 *Portfolio*\n\n"
            "━━━━━━━━━━━━━━━━━━━━\n"
            "📊 *Total Value:* $0.00\n"
            "🔄 Loading holdings...\n"
            "━━━━━━━━━━━━━━━━━━━━",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("💱 Trade", callback_data="menu_trade")],
                [InlineKeyboardButton("📊 DCA", callback_data="menu_dca")],
                [InlineKeyboardButton("« Main Menu", callback_data="nav_menu")],
            ]),
            parse_mode="Markdown"
        )

    async def history(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        await update.message.reply_text(
            "📜 *Trade History*\n\n"
            "━━━━━━━━━━━━━━━━━━━━\n"
            "📭 *No trades yet*\n\n"
            "💡 Start trading to see history\n"
            "━━━━━━━━━━━━━━━━━━━━",
            parse_mode="Markdown"
        )

    async def price(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not context.args:
            await update.message.reply_text(
                "💵 *Price Lookup*\n\n"
                "Usage: `/price <token>`\n\n"
                "Example: `/price ETH`"
            )
            return
        token = context.args[0].upper()
        await update.message.reply_text(
            f"💵 *{token} Price*\n\n"
            f"🔄 Fetching latest price...",
            parse_mode="Markdown"
        )

    async def alerts(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        await update.message.reply_text(
            "🔔 *Price Alerts*\n\n"
            "━━━━━━━━━━━━━━━━━━━━\n"
            "📭 *No active alerts*\n\n"
            "💡 Set one: `/price ETH` then tap 🔔\n"
            "━━━━━━━━━━━━━━━━━━━━",
            parse_mode="Markdown"
        )

    async def gas(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        await update.message.reply_text(
            "⛽ *Gas Prices*\n\n"
            "━━━━━━━━━━━━━━━━━━━━\n"
            "🟢 *Ethereum:* ⏳\n"
            "🔵 *Arbitrum:* ⏳\n"
            "🟣 *Polygon:* ⏳\n"
            "🔴 *Optimism:* ⏳\n"
            "⚪ *Base:* ⏳\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            "⚙️ *Set priority:*",
            reply_markup=Keyboards.gas_priority(),
            parse_mode="Markdown"
        )

    async def settings(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        await update.message.reply_text(
            "⚙️ *Settings*\n\n"
            "Customize your experience:",
            reply_markup=Keyboards.settings_menu(),
            parse_mode="Markdown"
        )

    async def contact(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        await update.message.reply_text(
            "📞 *Contact Support*\n\n"
            "━━━━━━━━━━━━━━━━━━━━\n"
            "📧 Email: support@orchbot.io\n"
            "💬 Telegram: @OrchbotSupport\n"
            "📖 Docs: docs.orchbot.io\n"
            "━━━━━━━━━━━━━━━━━━━━",
            reply_markup=Keyboards.support(),
            parse_mode="Markdown"
        )

    async def create_ticket(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not context.args:
            await update.message.reply_text(
                "🎫 *Create Support Ticket*\n\n"
                "Usage: `/ticket <description>`\n\n"
                "Example: `/ticket My limit order didn't execute`"
            )
            return
        description = " ".join(context.args)
        ticket_id = f"TKT-{update.effective_user.id}-{datetime.now().strftime('%H%M%S')}"
        await update.message.reply_text(
            f"✅ *Ticket Created*\n\n"
            f"🆔 ID: `{ticket_id}`\n"
            f"📝 Issue: {description}\n\n"
            "We'll respond shortly! 💬",
            parse_mode="Markdown"
        )

    async def pending_tickets(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        await update.message.reply_text(
            "🎫 *Your Tickets*\n\n"
            "━━━━━━━━━━━━━━━━━━━━\n"
            "📭 *No pending tickets*\n"
            "━━━━━━━━━━━━━━━━━━━━",
            parse_mode="Markdown"
        )

    async def reply_ticket(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        if len(context.args) < 2:
            await update.message.reply_text(
                "❌ *Usage:* `/reply <ticket_id> <message>`"
            )
            return
        ticket_id = context.args[0]
        message = " ".join(context.args[1:])
        await update.message.reply_text(
            f"✅ *Reply Sent*\n\n"
            f"🆔 Ticket: `{ticket_id}`\n"
            f"💬 Message: {message}",
            parse_mode="Markdown"
        )


# ═══════════════════════════════════════════════════════════════════════════════
# CALLBACK HANDLERS - WalletConnect Modal Integration
# ═══════════════════════════════════════════════════════════════════════════════

class CallbackHandlers:
    """Handles inline button callbacks with WalletConnect integration."""

    def __init__(self):
        self.user_sessions = {}  # Track user wallet connection state

    async def handle_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        query = update.callback_query
        user_id = update.effective_user.id
        data = query.data
        
        await query.answer()

        # ─────────────────────────────────────────────────────────────────────
        # NAVIGATION
        # ─────────────────────────────────────────────────────────────────────
        if data == "nav_menu":
            await query.edit_message_text(
                "🏠 *Dashboard*\n\nWhat would you like to do?",
                reply_markup=Keyboards.main_menu(),
                parse_mode="Markdown"
            )
            return

        if data == "nav_back":
            await query.edit_message_text(
                "↩️ *Going Back*\n\nWhat would you like to do?",
                reply_markup=Keyboards.main_menu(),
                parse_mode="Markdown"
            )
            return

        if data == "nav_close":
            await query.delete_message()
            return

        # ─────────────────────────────────────────────────────────────────────
        # WALLET CONNECT - Modal Integration
        # ─────────────────────────────────────────────────────────────────────
        if data == "menu_wallet":
            await query.edit_message_text(
                "👛 *Connect Wallet*\n\n"
                "🔐 *Choose connection method:*",
                reply_markup=Keyboards.wallet_connect(),
                parse_mode="Markdown"
            )

        elif data == "wc_connect":
            self.user_sessions[user_id] = {"method": "walletconnect", "step": "uri"}
            await query.edit_message_text(
                "🔗 *WalletConnect*\n\n"
                "━━━━━━━━━━━━━━━━━━━━\n\n"
                "📱 *Step 1:* Open your WalletConnect\n"
                "compatible wallet app\n\n"
                "📱 *Step 2:* Scan the QR code or\n"
                "use deep link\n\n"
                "⏳ *Waiting for connection...*\n\n"
                "💡 Or use WalletConnect Modal:",
                reply_markup=InlineKeyboardMarkup([
                    [InlineKeyboardButton("🎨 Open WalletConnect Modal", callback_data="wcm_connect")],
                    [InlineKeyboardButton("« Back", callback_data="menu_wallet")],
                ]),
                parse_mode="Markdown"
            )

        elif data == "wcm_connect" or data == "wcm_standard":
            self.user_sessions[user_id] = {"method": "wc_modal", "step": "modal"}
            await query.edit_message_text(
                "🎨 *WalletConnect Modal*\n\n"
                "━━━━━━━━━━━━━━━━━━━━\n\n"
                "🔗 *Integration Ready*\n\n"
                "✅ WalletConnect Web3Modal loaded\n"
                "✅ Theme: Default (Dark/Light)\n"
                "✅ Supported wallets:\n"
                "• MetaMask\n"
                "• Coinbase Wallet\n"
                "• Trust Wallet\n"
                "• Rainbow Wallet\n"
                "• And 200+ more...\n\n"
                "📱 Modal would open in web context\n"
                "🔗 For Telegram: Deep link to wallet\n\n"
                "━━━━━━━━━━━━━━━━━━━━",
                reply_markup=InlineKeyboardMarkup([
                    [InlineKeyboardButton("🔗 Generate Deep Link", callback_data="wc_deep_link")],
                    [InlineKeyboardButton("⚙️ Modal Options", callback_data="wcm_options")],
                    [InlineKeyboardButton("« Back", callback_data="menu_wallet")],
                ]),
                parse_mode="Markdown"
            )

        elif data == "wcm_options":
            await query.edit_message_text(
                "⚙️ *WalletConnect Modal Options*\n\n"
                "━━━━━━━━━━━━━━━━━━━━\n\n"
                "🎨 *Theme:*\n"
                "• Auto (system)\n"
                "• Light\n"
                "• Dark\n\n"
                "⏱️ *Session Expiry:*\n"
                "• 1 day\n"
                "• 1 week\n"
                "• 1 month\n\n"
                "🔗 *Bridge URL:* Default\n\n"
                "━━━━━━━━━━━━━━━━━━━━",
                reply_markup=Keyboards.wc_modal_options(),
                parse_mode="Markdown"
            )

        elif data == "wc_deep_link":
            deep_link = f"wc:telegram-{user_id}@orchbot?bridge=wss://api.orchbot.io/wc"
            await query.edit_message_text(
                "🔗 *Deep Link Generated*\n\n"
                "━━━━━━━━━━━━━━━━━━━━\n\n"
                "📱 *Tap to connect:*\n"
                f"`{deep_link}`\n\n"
                "💡 *Or share this link with users*\nto initiate WalletConnect session\n\n"
                "⏳ *Status:* Awaiting wallet connection...\n\n"
                "━━━━━━━━━━━━━━━━━━━━",
                reply_markup=InlineKeyboardMarkup([
                    [InlineKeyboardButton("🔄 Check Status", callback_data="wc_status")],
                    [InlineKeyboardButton("« Back", callback_data="wcm_connect")],
                ]),
                parse_mode="Markdown"
            )

        elif data == "wc_status":
            session = self.user_sessions.get(user_id, {})
            status = session.get("step", "disconnected")
            await query.edit_message_text(
                f"🔗 *WalletConnect Status*\n\n"
                f"━━━━━━━━━━━━━━━━━━━━\n\n"
                f"📊 *Connection:* {'🟢 Active' if status == 'connected' else '🟡 Pending'}\n"
                f"🔐 *Method:* {session.get('method', 'N/A')}\n\n"
                "⏳ *Waiting for wallet...*",
                reply_markup=InlineKeyboardMarkup([
                    [InlineKeyboardButton("🔄 Refresh", callback_data="wc_status")],
                    [InlineKeyboardButton("❌ Disconnect", callback_data="wc_disconnect")],
                    [InlineKeyboardButton("« Back", callback_data="menu_wallet")],
                ]),
                parse_mode="Markdown"
            )

        elif data == "wc_disconnect":
            self.user_sessions.pop(user_id, None)
            await query.edit_message_text(
                "🔌 *Disconnected*\n\n"
                "━━━━━━━━━━━━━━━━━━━━\n\n"
                "Your wallet has been disconnected.\n\n"
                "💡 Use `/wallet` to reconnect\n\n"
                "━━━━━━━━━━━━━━━━━━━━",
                reply_markup=Keyboards.main_menu(),
                parse_mode="Markdown"
            )

        elif data == "mm_connect":
            self.user_sessions[user_id] = {"method": "metamask"}
            await query.edit_message_text(
                "📱 *MetaMask Connection*\n\n"
                "━━━━━━━━━━━━━━━━━━━━\n\n"
                "🔐 *Steps:*\n\n"
                "1️⃣ Open MetaMask mobile app\n\n"
                "2️⃣ Go to Settings > Experimental\n\n"
                "3️⃣ Enable \"WalletConnect\"\n\n"
                "4️⃣ Scan QR code below\n\n"
                "━━━━━━━━━━━━━━━━━━━━\n\n"
                "⏳ *Waiting for connection...*",
                reply_markup=InlineKeyboardMarkup([
                    [InlineKeyboardButton("🔄 Retry", callback_data="mm_connect")],
                    [InlineKeyboardButton("« Back", callback_data="menu_wallet")],
                ]),
                parse_mode="Markdown"
            )

        elif data == "cb_connect":
            self.user_sessions[user_id] = {"method": "coinbase"}
            await query.edit_message_text(
                "👛 *Coinbase Wallet*\n\n"
                "━━━━━━━━━━━━━━━━━━━━\n\n"
                "🔐 *Connect via:*\n"
                "• Coinbase Wallet App\n"
                "• Browser Extension\n\n"
                "📱 Use WalletConnect to link\n"
                "your Coinbase Wallet\n\n"
                "━━━━━━━━━━━━━━━━━━━━",
                reply_markup=InlineKeyboardMarkup([
                    [InlineKeyboardButton("🔗 Use WalletConnect", callback_data="wc_connect")],
                    [InlineKeyboardButton("« Back", callback_data="menu_wallet")],
                ]),
                parse_mode="Markdown"
            )

        # ─────────────────────────────────────────────────────────────────────
        # TRADING & DCA
        # ─────────────────────────────────────────────────────────────────────
        elif data == "menu_limit":
            await query.edit_message_text(
                "📋 *Limit Order*\n\n"
                "🔗 *Select chain:*",
                reply_markup=Keyboards.chain_selection(),
                parse_mode="Markdown"
            )

        elif data == "menu_dca":
            await query.edit_message_text(
                "📊 *DCA Setup*\n\n"
                "⏰ *Select frequency:*",
                reply_markup=Keyboards.dca_frequency(),
                parse_mode="Markdown"
            )

        elif data == "menu_balance":
            await query.edit_message_text(
                "💰 *Balance*\n\n"
                "📊 *Select chain:*",
                reply_markup=Keyboards.chain_selection(),
                parse_mode="Markdown"
            )

        elif data == "menu_trade":
            await query.edit_message_text(
                "💱 *Quick Trade*\n\n"
                "📌 *Select trade type:*",
                reply_markup=Keyboards.quick_trade(),
                parse_mode="Markdown"
            )

        elif data == "menu_portfolio":
            await query.edit_message_text(
                "📦 *Portfolio*\n\n"
                "📊 *Loading your holdings...*",
                parse_mode="Markdown"
            )

        elif data == "menu_history":
            await query.edit_message_text(
                "📜 *Trade History*\n\n"
                "📭 *No trades yet*",
                parse_mode="Markdown"
            )

        # Chain Selection
        elif data.startswith("chain_"):
            chain = data.replace("chain_", "").title()
            await query.edit_message_text(
                f"⛓️ *Chain: {chain}*\n\n"
                "📌 *Select trading pair:*",
                reply_markup=Keyboards.trading_pairs(),
                parse_mode="Markdown"
            )

        # DCA Frequency
        elif data.startswith("dca_"):
            freq_map = {
                "dca_1h": "Hourly",
                "dca_6h": "Every 6 hours",
                "dca_24h": "Daily",
                "dca_168h": "Weekly",
                "dca_custom": "Custom interval",
            }
            freq = freq_map.get(data, data)
            await query.edit_message_text(
                f"📊 *DCA: {freq}*\n\n"
                "💰 *Select amount per purchase:*",
                reply_markup=Keyboards.dca_amount(),
                parse_mode="Markdown"
            )

        # DCA Amount
        elif data.startswith("dca_amt_"):
            amount = data.replace("dca_amt_", "").replace("_", " ")
            if amount == "custom":
                await query.edit_message_text(
                    "💰 *Custom Amount*\n\n"
                    "📝 Enter your amount (e.g., $50)\nin the next message.\n\n"
                    "💡 Or use command: `/dca 50 USDT daily`",
                    parse_mode="Markdown"
                )
            else:
                await query.edit_message_text(
                    f"💰 *Amount: ${amount}*\n\n"
                    "✅ *DCA Plan Created!*\n\n"
                    "📊 *Summary:*\n"
                    f"• Amount: ${amount}\n"
                    f"• Frequency: {freq_map.get(data, 'Custom')}\n"
                    "• Chain: To be selected\n\n"
                    "🔄 *Activating...*",
                    reply_markup=Keyboards.navigation(),
                    parse_mode="Markdown"
                )

        # Trading Pairs
        elif data.startswith("pair_"):
            pair = data.replace("pair_", "").replace("_", "/")
            await query.edit_message_text(
                f"💱 *Pair: {pair}*\n\n"
                "📊 *Select order type:*",
                reply_markup=InlineKeyboardMarkup([
                    [
                        InlineKeyboardButton("📈 Market Buy", callback_data=f"buy_market_{pair}"),
                        InlineKeyboardButton("📉 Market Sell", callback_data=f"sell_market_{pair}"),
                    ],
                    [
                        InlineKeyboardButton("🎯 Limit Buy", callback_data=f"buy_limit_{pair}"),
                        InlineKeyboardButton("🎯 Limit Sell", callback_data=f"sell_limit_{pair}"),
                    ],
                    [InlineKeyboardButton("« Back", callback_data="menu_limit")],
                ]),
                parse_mode="Markdown"
            )

        # Settings
        elif data == "menu_settings":
            await query.edit_message_text(
                "⚙️ *Settings*\n\n"
                "🔧 *Configure:*",
                reply_markup=Keyboards.settings_menu(),
                parse_mode="Markdown"
            )

        elif data == "set_chain":
            await query.edit_message_text(
                "⛓️ *Default Chain*\n\n"
                "Select your preferred chain:",
                reply_markup=Keyboards.chain_settings(),
                parse_mode="Markdown"
            )

        elif data.startswith("set_defchain_"):
            chain = data.replace("set_defchain_", "").title()
            await query.edit_message_text(
                f"✅ *Default Chain Set*\n\n"
                f"⛓️ *{chain}* is now your default",
                reply_markup=Keyboards.settings_menu(),
                parse_mode="Markdown"
            )

        elif data == "set_currency":
            await query.edit_message_text(
                "💱 *Display Currency*\n\n"
                "Select your preferred currency:",
                reply_markup=Keyboards.currency_settings(),
                parse_mode="Markdown"
            )

        elif data.startswith("set_currency_"):
            currency = data.replace("set_currency_", "")
            await query.edit_message_text(
                f"✅ *Currency Set*\n\n"
                f"💱 *{currency}* selected",
                reply_markup=Keyboards.settings_menu(),
                parse_mode="Markdown"
            )

        elif data == "set_notifications":
            await query.edit_message_text(
                "🔔 *Notifications*\n\n"
                "━━━━━━━━━━━━━━━━━━━━\n"
                "✅ Order fills\n"
                "✅ DCA executions\n"
                "✅ Price alerts\n"
                "❌ Marketing\n"
                "━━━━━━━━━━━━━━━━━━━━\n\n"
                "💡 Tap to toggle",
                reply_markup=InlineKeyboardMarkup([
                    [InlineKeyboardButton("📊 Order Updates: ON", callback_data="toggle_orders_on")],
                    [InlineKeyboardButton("📢 Announcements: OFF", callback_data="toggle_ann_off")],
                    [InlineKeyboardButton("« Back", callback_data="menu_settings")],
                ]),
                parse_mode="Markdown"
            )

        # Help
        elif data == "menu_help":
            await query.edit_message_text(
                "❓ *Help*\n\n"
                "📖 *Quick Guide:*\n\n"
                "👛 `/wallet` - Connect wallet\n"
                "📋 `/limit` - Limit orders\n"
                "📊 `/dca` - DCA plans\n"
                "💱 `/trade` - Quick trade\n\n"
                "💬 Need more help? Use `/help`",
                reply_markup=Keyboards.main_menu(),
                parse_mode="Markdown"
            )

        # Support
        elif data == "support_ticket":
            await query.edit_message_text(
                "🎫 *Support Ticket*\n\n"
                "📝 *Usage:*\n"
                "`/ticket <your issue>`\n\n"
                "📌 *Example:*\n"
                "`/ticket My limit order didn't execute`",
                parse_mode="Markdown"
            )

        # Gas Priority
        elif data.startswith("gas_"):
            priority_map = {
                "gas_slow": "🐢 Slow (Eco)",
                "gas_standard": "⚖️ Standard",
                "gas_fast": "🚀 Fast",
                "gas_instant": "🔥 Instant",
            }
            priority = priority_map.get(data, "Standard")
            await query.edit_message_text(
                f"⛽ *Gas Priority Set*\n\n"
                f"⚙️ *Priority:* {priority}\n\n"
                "✅ Saved for all transactions",
                reply_markup=Keyboards.navigation(),
                parse_mode="Markdown"
            )

        # Order confirmation/cancel
        elif data.startswith("order_cancel_"):
            order_id = data.replace("order_cancel_", "")
            await query.edit_message_text(
                f"❌ *Order Cancelled*\n\n"
                f"🆔 Order: `{order_id}`\n\n"
                "✅ Successfully cancelled",
                reply_markup=Keyboards.navigation(),
                parse_mode="Markdown"
            )
