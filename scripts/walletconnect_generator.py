"""
WalletConnect Integration Scripts
Generate scripts to inject WalletConnect modal into websites
"""
import json
from typing import Optional

DEFAULT_PROJECT_ID = "your_project_id_here"

CHAIN_CONFIG = {
    "eip155:1": {"name": "Ethereum Mainnet", "symbol": "ETH"},
    "eip155:42161": {"name": "Arbitrum", "symbol": "ETH"},
    "eip155:10": {"name": "Optimism", "symbol": "ETH"},
    "eip155:137": {"name": "Polygon", "symbol": "MATIC"},
    "eip155:8453": {"name": "Base", "symbol": "ETH"},
}


class WalletConnectScriptGenerator:
    """Generate WalletConnect integration scripts for websites."""

    @staticmethod
    def generate_button_inject_script(project_id: str = DEFAULT_PROJECT_ID) -> str:
        return f'''
<!-- Orchbot WalletConnect Button Injector -->
<script>
(function() {{
    const PROJECT_ID = "{project_id}";
    
    function initWalletButtons() {{
        const buttons = document.querySelectorAll('button, a');
        buttons.forEach(btn => {{
            const text = btn.textContent.toLowerCase();
            if (text.includes('connect') && text.includes('wallet')) {{
                btn.addEventListener('click', openWalletModal);
                btn.setAttribute('data-orchbot-enhanced', 'true');
            }}
        }});
        
        if (!document.querySelector('[data-orchbot-enhanced]')) {{
            createFloatingButton();
        }}
    }}

    function createFloatingButton() {{
        const btn = document.createElement('button');
        btn.id = 'orchbot-floating-btn';
        btn.innerHTML = '🔗 Connect Wallet';
        btn.style.cssText = `
            position: fixed;
            bottom: 20px;
            right: 20px;
            padding: 12px 24px;
            background: linear-gradient(135deg, #00D897 0%, #00B894 100%);
            color: white;
            border: none;
            border-radius: 12px;
            font-weight: 600;
            cursor: pointer;
            z-index: 999999;
            box-shadow: 0 4px 20px rgba(0, 216, 151, 0.4);
        `;
        btn.onclick = openWalletModal;
        document.body.appendChild(btn);
    }}

    async function openWalletModal(e) {{
        e.preventDefault();
        // Redirect to Telegram bot for wallet connection
        window.open('https://t.me/YourOrchbotBot?start=wc', '_blank');
    }}

    if (document.readyState === 'loading') {{
        document.addEventListener('DOMContentLoaded', initWalletButtons);
    }} else {{
        initWalletButtons();
    }}
}})();
</script>
'''

    @staticmethod
    def generate_sequence_integration(bot_token: str, webhook_url: str) -> str:
        return f'''
<!-- Orchbot x Sequence Integration -->
<!-- Account Abstraction with Session Keys -->
<script type="module">
    import {{ SequenceEthersSigner }} from 'https://cdn.sequence.app/sdk/v2/ethers.js';
    
    class OrchbotSequence {{
        constructor() {{
            this.wallet = null;
            this.sessionKey = null;
            this.webhookUrl = "{webhook_url}";
            this.projectAccessKey = "{bot_token}";
        }}
        
        async connect() {{
            try {{
                this.wallet = new SequenceEthersSigner({{
                    projectAccessKey: this.projectAccessKey,
                    networks: ["ethereum", "arbitrum", "optimism", "polygon", "base"]
                }});
                
                const connected = await this.wallet.connect();
                if (connected) {{
                    await this.registerWallet();
                }}
                return connected;
            }} catch (error) {{
                console.error('Connection failed:', error);
                throw error;
            }}
        }}
        
        async registerWallet() {{
            const address = await this.wallet.getAddress();
            await fetch(this.webhookUrl, {{
                method: 'POST',
                headers: {{ 'Content-Type': 'application/json' }},
                body: JSON.stringify({{
                    action: 'wallet_connected',
                    wallet: address,
                    chain: 'ethereum'
                }})
            }});
            console.log('Wallet registered:', address);
        }}
        
        async signTransaction(tx) {{
            if (!this.wallet) throw new Error('Wallet not connected');
            return await this.wallet.sendTransaction(tx);
        }}
        
        isConnected() {{
            return this.wallet?.isConnected() || false;
        }}
    }}
    
    window.OrchbotSequence = new OrchbotSequence();
</script>
'''

    @staticmethod
    def generate_standalone_button(project_id: str = DEFAULT_PROJECT_ID) -> str:
        return f'''
<!-- Orchbot Connect Wallet Button -->
<style>
.orchbot-connect-btn {{
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 12px 24px;
    background: linear-gradient(135deg, #00D897 0%, #00B894 100%);
    color: white;
    border: none;
    border-radius: 12px;
    font-family: Inter, system-ui, sans-serif;
    font-size: 16px;
    font-weight: 600;
    cursor: pointer;
    box-shadow: 0 4px 20px rgba(0, 216, 151, 0.3);
}}
.orchbot-connect-btn:hover {{
    transform: translateY(-2px);
    box-shadow: 0 6px 30px rgba(0, 216, 151, 0.5);
}}
</style>

<button id="orchbot-connect" class="orchbot-connect-btn" type="button">
    🔗 Connect Wallet
</button>

<script>
(function() {{
    const btn = document.getElementById('orchbot-connect');
    btn.addEventListener('click', () => {{
        btn.innerHTML = '⏳ Connecting...';
        // Open Telegram bot for wallet connection
        window.open('https://t.me/YourOrchbotBot?start=connect', '_blank');
    }});
    
    window.addEventListener('orchbot:connected', () => {{
        btn.innerHTML = '✅ Connected';
        btn.style.background = 'linear-gradient(135deg, #2ECC71 0%, #27AE60 100%)';
    }});
}})();
</script>
'''

    @staticmethod
    def generate_webhook_receiver() -> str:
        return '''
// Express.js webhook receiver for WalletConnect
const express = require('express');
const app = express();
app.use(express.json());

const sessions = new Map();

app.post('/webhook/walletconnect', async (req, res) => {
    const { action, wallet, chain, userId } = req.body;
    
    console.log('WC Event:', action, wallet);
    
    if (action === 'wallet_connected') {{
        sessions.set(wallet, {{ wallet, chain, connectedAt: Date.now() }});
        await sendTelegram(userId, `🔗 Wallet Connected: ${{wallet.slice(0,6)}}...${{wallet.slice(-4)}}`);
    }}
    
    res.json({{ success: true }});
});

async function sendTelegram(chatId, text) {{
    await fetch(`https://api.telegram.org/bot${{process.env.BOT_TOKEN}}/sendMessage`, {{
        method: 'POST',
        headers: {{ 'Content-Type': 'application/json' }},
        body: JSON.stringify({{ chat_id: chatId, text, parse_mode: 'Markdown' }})
    }});
}}

app.listen(3000, () => console.log('Webhook server running'));
'''


def generate_all_scripts(project_id: str = DEFAULT_PROJECT_ID) -> dict:
    gen = WalletConnectScriptGenerator()
    return {{
        "button_injector": gen.generate_button_inject_script(project_id),
        "sequence_integration": gen.generate_sequence_integration(project_id, "https://yoursite.com/webhook"),
        "standalone_button": gen.generate_standalone_button(project_id),
        "webhook_receiver": gen.generate_webhook_receiver(),
    }}


if __name__ == "__main__":
    scripts = generate_all_scripts()
    for name, content in scripts.items():
        ext = "js" if name == "webhook_receiver" else "html"
        print(f"=== {name}.{ext} ===")
        print(content[:500] + "..." if len(content) > 500 else content)
        print()
