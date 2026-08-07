# Orchbot Web Integration

Add WalletConnect to any website with one script tag.

## Quick Start

### 1. Configure the Script

Edit `wc-button-injector.js` and set your credentials:

```javascript
const CONFIG = {
    botToken: '123456789:ABCdefGHIjklMNOpqrsTUVwxyz',  // From @BotFather
    botDomain: 'https://your-server.com',  // Your webhook server
    chains: [1, 42161, 10, 137, 8453]  // ETH, ARB, OP, MATIC, BASE
};
```

### 2. Add to Your Website

```html
<!-- Add before </body> -->
<script src="https://your-domain.com/wc-button-injector.js"></script>
```

### 3. Start Webhook Server

```bash
# Install dependencies
npm install express

# Set environment variables
export TELEGRAM_BOT_TOKEN="your-token"
export PORT=3000

# Run server
node webhook-server.js
```

## Features

- 🦊 MetaMask
- 🔗 WalletConnect  
- 💼 Coinbase Wallet
- ⚡ Sequence (Smart Wallet)
- 📱 Telegram (via Bot)

## API

```javascript
// Connect wallet
window.OrchbotWallet.connect();

// Check if connected
window.OrchbotWallet.isConnected();

// Get wallet address
window.OrchbotWallet.getAddress();

// Listen for connection
window.OrchbotWallet.onConnected((data) => {
    console.log('Connected:', data.address);
});

// Disconnect
window.OrchbotWallet.disconnect();
```

## Customization

### Position
```javascript
// Add to CONFIG:
position: 'bottom-right'  // or 'bottom-left', 'top-right', 'top-left'
```

### Colors
```javascript
// Edit STYLES and change:
background: linear-gradient(135deg, #00D897, #00B894)
```

## How It Works

```
Website                        Telegram Bot                    Webhook Server
  │                                 │                                │
  │──Click "Connect"───────────────▶│                                │
  │                                 │                                │
  │◀─Open Telegram Bot────────────│                                │
  │                                 │──Wallet Connected──────────────▶│
  │                                 │                                │
  │◀─Session Confirmed─────────────│                                │
  │                                 │                                │
  │──Show "Connected"─────────────│                                │
```

## Session Flow

1. User clicks connect on website
2. Telegram bot opens with deep link
3. User approves connection in bot
4. Bot notifies webhook server
5. Website polls and detects connection
6. UI updates to "Connected" state

## Files

- `wc-button-injector.js` - Drop-in script for websites
- `webhook-server.js` - Node.js webhook receiver
- `README.md` - This file
