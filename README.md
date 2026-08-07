# Orchbot

Telegram bot for decentralized crypto trading with multi-chain support, limit orders & DCA automation

## Features

- **Multi-Chain Support**: Ethereum, Arbitrum, Optimism, Polygon, Base
- **Limit Orders**: Set price triggers for automated trading
- **DCA (Dollar-Cost Averaging)**: Schedule recurring purchases
- **Telegram Interface**: Easy-to-use bot commands
- **Async Architecture**: Built with Python asyncio for performance

## Requirements

- Python 3.10+
- Telegram Bot Token (from @BotFather)
- RPC endpoints for each chain (Alchemy, Infura, etc.)

## Quick Start

1. **Clone & Setup Environment**
```bash
git clone <repo-url>
cd orchbot
python -m venv venv
source venv/bin/activate  # Linux/Mac
pip install -r requirements.txt
```

2. **Configure**
```bash
cp .env.example .env
# Edit .env with your tokens
```

3. **Set Environment Variables**
```bash
export TELEGRAM_BOT_TOKEN="your_token_here"
export ETHEREUM_RPC_URL="https://eth-mainnet.g.alchemy.com/v7/..."
export ARBITRUM_RPC_URL="https://arb-mainnet.g.alchemy.com/v7/..."
# ... add other chains as needed
```

4. **Run**
```bash
python main.py
```

## Bot Commands

| Command | Description |
|---------|-------------|
| /start | Welcome message & overview |
| /wallet <address> | Set your wallet address |
| /limit | Create a limit order |
| /dca | Set up DCA plan |
| /orders | View active orders |
| /cancel <id> | Cancel an order |
| /settings | Configure preferences |
| /help | Show help |

## Project Structure

```
orchbot/
├── bot/              # Telegram bot & handlers
├── config/           # Settings & chain config
├── core/             # Trading engine, price oracle, DCA
├── db/               # Database models
├── handlers/         # Custom order handlers
├── tests/            # Unit tests
├── main.py           # Entry point
└── requirements.txt
```

## Development

```bash
# Install dev dependencies
pip install -e ".[dev]"

# Run tests
pytest

# Format code
black .
ruff check .
```

## Architecture

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│   Telegram  │────▶│    Bot      │────▶│   Core      │
│    User     │     │  Handlers   │     │  Trading    │
└─────────────┘     └─────────────┘     └─────────────┘
                           │                    │
                           ▼                    ▼
                    ┌─────────────┐     ┌─────────────┐
                    │   Database  │     │   Chain     │
                    │   Models    │     │   Manager   │
                    └─────────────┘     └─────────────┘
```

## License

MIT
