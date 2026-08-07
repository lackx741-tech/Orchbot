/**
 * Orchbot Webhook Server
 * 
 * Receives wallet connection events from the website
 * and notifies the Telegram bot.
 * 
 * Run: node webhook-server.js
 */

const express = require('express');
const crypto = require('crypto');
const app = express();

app.use(express.json());

// Active sessions storage
const sessions = new Map();

// Config
const CONFIG = {
    port: process.env.PORT || 3000,
    telegramToken: process.env.TELEGRAM_BOT_TOKEN,
    webhookSecret: process.env.WEBHOOK_SECRET || 'your-secret'
};

// ═══════════════════════════════════════════════════════════════════════════
// WEBHOOK ENDPOINTS
// ═══════════════════════════════════════════════════════════════════════════

/**
 * POST /webhook/wc
 * Receives wallet connection events from website
 */
app.post('/webhook/wc', async (req, res) => {
    const { action, wallet, type, timestamp } = req.body;
    
    console.log(`[WC Webhook] ${action}: ${wallet} (${type})`);
    
    if (action === 'wallet_connected') {
        // Store session
        sessions.set(wallet.toLowerCase(), {
            wallet,
            type,
            connectedAt: timestamp || Date.now()
        });
        
        // Notify Telegram
        await sendTelegramNotification(wallet, type);
    }
    
    res.json({ success: true });
});

/**
 * POST /webhook/telegram
 * Telegram sends session confirmation here
 */
app.post('/webhook/telegram', async (req, res) => {
    const { sessionId, wallet, confirmed } = req.body;
    
    if (confirmed && wallet) {
        // Signal website via localStorage key
        console.log(`[Telegram] Session confirmed: ${sessionId} -> ${wallet}`);
        
        // Store the connection for polling
        sessions.set(sessionId, {
            wallet,
            type: 'telegram',
            connectedAt: Date.now()
        });
    }
    
    res.json({ success: true });
});

/**
 * GET /session/:sessionId
 * Website polls this to check connection status
 */
app.get('/session/:sessionId', (req, res) => {
    const { sessionId } = req.params;
    const session = sessions.get(sessionId);
    
    if (session) {
        sessions.delete(sessionId);
        res.json({ connected: true, wallet: session.wallet, type: session.type });
    } else {
        res.json({ connected: false });
    }
});

/**
 * GET /health
 * Health check endpoint
 */
app.get('/health', (req, res) => {
    res.json({ status: 'ok', sessions: sessions.size });
});

// ═══════════════════════════════════════════════════════════════════════════
// TELEGRAM NOTIFICATION
// ═══════════════════════════════════════════════════════════════════════════

async function sendTelegramNotification(wallet, type) {
    if (!CONFIG.telegramToken) {
        console.log('[Telegram] No token configured');
        return;
    }
    
    const message = `🔗 *Wallet Connected*\n\n` +
        `Address: \`${wallet.slice(0, 6)}...${wallet.slice(-4)}\`\n` +
        `Type: ${getWalletEmoji(type)} ${type}\n` +
        `Time: ${new Date().toISOString()}`;
    
    // You would typically look up user chat IDs from a database
    // For now, just log it
    console.log('[Telegram] Would send:', message);
    
    /*
    // Uncomment and implement user lookup:
    const userChatId = await getUserChatIdForWallet(wallet);
    if (userChatId) {
        await fetch(`https://api.telegram.org/bot${CONFIG.telegramToken}/sendMessage`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                chat_id: userChatId,
                text: message,
                parse_mode: 'Markdown'
            })
        });
    }
    */
}

function getWalletEmoji(type) {
    const emojis = {
        metamask: '🦊',
        walletconnect: '🔗',
        coinbase: '💼',
        sequence: '⚡',
        telegram: '📱'
    };
    return emojis[type] || '💳';
}

// ═══════════════════════════════════════════════════════════════════════════
// START SERVER
// ═══════════════════════════════════════════════════════════════════════════

app.listen(CONFIG.port, () => {
    console.log(`🔗 Orchbot Webhook Server`);
    console.log(`   Port: ${CONFIG.port}`);
    console.log(`   Endpoints:`);
    console.log(`   - POST /webhook/wc`);
    console.log(`   - POST /webhook/telegram`);
    console.log(`   - GET  /session/:id`);
    console.log(`   - GET  /health`);
});

// Export for testing
module.exports = app;
