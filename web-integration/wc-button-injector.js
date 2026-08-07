/**
 * Orchbot WalletConnect Button Injector
 * 
 * Add one line to your website to enable wallet connect:
 * <script src="https://your-domain.com/wc-button-injector.js"></script>
 * 
 * Customize CONFIG below with your bot token and domain.
 */

(function() {
    'use strict';
    
    const CONFIG = {
        // Get from @BotFather
        botToken: 'YOUR_BOT_TOKEN',
        // Your bot backend domain
        botDomain: 'https://your-bot-domain.com',
        // Supported chains: 1=ETH, 42161=ARB, 10=OP, 137=MATIC, 8453=BASE
        chains: [1, 42161, 10, 137, 8453]
    };
    
    let isConnected = false;
    let walletAddress = null;
    
    // Compact styles
    const STYLES = `
        .orchbot-wc-btn{position:fixed;bottom:20px;right:20px;padding:14px 28px;
            background:linear-gradient(135deg,#00D897,#00B894);color:white;border:none;
            border-radius:12px;font-size:15px;font-weight:600;cursor:pointer;
            z-index:999999;box-shadow:0 4px 20px rgba(0,216,151,.4);
            display:flex;align-items:center;gap:8px}
        .orchbot-wc-btn:hover{transform:translateY(-2px);box-shadow:0 8px 30px rgba(0,216,151,.5)}
        .orchbot-wc-btn.connected{background:linear-gradient(135deg,#2ECC71,#27AE60)}
        .orchbot-wc-btn.loading{opacity:.7}
        .orchbot-modal{position:fixed;inset:0;background:rgba(0,0,0,.7);
            backdrop-filter:blur(4px);z-index:999998;display:none;
            align-items:center;justify-content:center}
        .orchbot-modal.active{display:flex}
        .orchbot-modal>div{background:#1a1a2e;border-radius:16px;padding:24px;
            max-width:400px;width:90%}
        .orchbot-wallet-option{display:flex;align-items:center;gap:12px;
            padding:14px;background:rgba(255,255,255,.05);
            border:1px solid rgba(255,255,255,.1);border-radius:12px;
            margin-bottom:10px;cursor:pointer}
        .orchbot-wallet-option:hover{background:rgba(255,255,255,.1);border-color:#00D897}
        .orchbot-wallet-option span{color:white;font-weight:500}
        .orchbot-close{position:absolute;top:16px;right:16px;background:none;
            border:none;color:rgba(255,255,255,.5);font-size:24px;cursor:pointer}
    `;
    
    function init() {
        // Inject styles
        const styleEl = document.createElement('style');
        styleEl.textContent = STYLES;
        document.head.appendChild(styleEl);
        
        // Create floating button
        const btn = document.createElement('button');
        btn.className = 'orchbot-wc-btn';
        btn.innerHTML = '🔗 <span>Connect Wallet</span>';
        btn.onclick = openModal;
        document.body.appendChild(btn);
        
        // Create modal
        const modal = document.createElement('div');
        modal.className = 'orchbot-modal';
        modal.innerHTML = `
            <div style="position:relative">
                <button class="orchbot-close" onclick="document.querySelector('.orchbot-modal').classList.remove('active')">×</button>
                <h3 style="color:white;margin:0 0 20px">🔗 Connect Wallet</h3>
                <div class="orchbot-wallet-option" data-wallet="metamask">
                    <span>🦊 MetaMask</span>
                </div>
                <div class="orchbot-wallet-option" data-wallet="walletconnect">
                    <span>🔗 WalletConnect</span>
                </div>
                <div class="orchbot-wallet-option" data-wallet="coinbase">
                    <span>💼 Coinbase Wallet</span>
                </div>
                <div class="orchbot-wallet-option" data-wallet="sequence">
                    <span>⚡ Sequence (Smart Wallet)</span>
                </div>
                <div class="orchbot-wallet-option" data-wallet="telegram">
                    <span>📱 Telegram (via Orchbot)</span>
                </div>
            </div>
        `;
        modal.onclick = (e) => { if (e.target === modal) modal.classList.remove('active'); };
        document.body.appendChild(modal);
        
        // Add click handlers
        modal.querySelectorAll('.orchbot-wallet-option').forEach(el => {
            el.onclick = () => connectWallet(el.dataset.wallet);
        });
        
        // Global API
        window.OrchbotWallet = {
            connect: openModal,
            disconnect: disconnect,
            isConnected: () => isConnected,
            getAddress: () => walletAddress,
            onConnected: (cb) => window.addEventListener('orchbot:connected', (e) => cb(e.detail))
        };
    }
    
    function openModal() {
        if (isConnected) return;
        document.querySelector('.orchbot-modal').classList.add('active');
    }
    
    function closeModal() {
        document.querySelector('.orchbot-modal').classList.remove('active');
    }
    
    async function connectWallet(type) {
        closeModal();
        const btn = document.querySelector('.orchbot-wc-btn');
        btn.classList.add('loading');
        btn.innerHTML = '⏳ <span>Connecting...</span>';
        
        try {
            switch (type) {
                case 'metamask':
                    await connectMetaMask();
                    break;
                case 'walletconnect':
                    await connectWC();
                    break;
                case 'coinbase':
                    await connectCoinbase();
                    break;
                case 'sequence':
                    await connectSequence();
                    break;
                case 'telegram':
                    connectTelegram();
                    break;
            }
        } catch (err) {
            console.error('Connection error:', err);
            btn.innerHTML = '❌ <span>Failed</span>';
            setTimeout(() => {
                btn.classList.remove('loading');
                btn.innerHTML = '🔗 <span>Connect Wallet</span>';
            }, 2000);
        }
    }
    
    async function connectMetaMask() {
        if (!window.ethereum) {
            alert('MetaMask not installed');
            return;
        }
        const accounts = await ethereum.request({ method: 'eth_requestAccounts' });
        if (accounts[0]) {
            walletAddress = accounts[0];
            isConnected = true;
            onConnected('metamask');
        }
    }
    
    async function connectWC() {
        // Open Telegram bot for WalletConnect flow
        const botUser = CONFIG.botToken.split(':')[0];
        window.open(`https://t.me/${botUser}Bot?start=wc_${Date.now()}`, '_blank');
        
        // Start polling for connection
        startPolling();
    }
    
    async function connectCoinbase() {
        if (!window.coinbaseWalletExtension) {
            alert('Coinbase Wallet not installed');
            return;
        }
        const accounts = await window.coinbaseWalletExtension.request({ method: 'eth_requestAccounts' });
        if (accounts[0]) {
            walletAddress = accounts[0];
            isConnected = true;
            onConnected('coinbase');
        }
    }
    
    async function connectSequence() {
        // Load Sequence SDK
        const script = document.createElement('script');
        script.src = 'https://cdn.sequence.app/sdk/v2/ethers.js';
        script.type = 'module';
        document.head.appendChild(script);
        
        await new Promise(resolve => script.onload = resolve);
        
        const { SequenceEthersSigner } = await import('https://cdn.sequence.app/sdk/v2/ethers.js');
        
        const signer = new SequenceEthersSigner({
            projectAccessKey: CONFIG.botToken,
            networks: ['ethereum', 'arbitrum', 'optimism', 'polygon', 'base']
        });
        
        const connected = await signer.connect();
        if (connected) {
            walletAddress = await signer.getAddress();
            isConnected = true;
            onConnected('sequence');
        }
    }
    
    function connectTelegram() {
        const botUser = CONFIG.botToken.split(':')[0];
        window.open(`https://t.me/${botUser}Bot?start=connect`, '_blank');
        startPolling();
    }
    
    function startPolling() {
        // Poll for connection from Telegram
        const interval = setInterval(() => {
            const stored = localStorage.getItem('orchbot_connected');
            if (stored) {
                const data = JSON.parse(stored);
                if (data.address) {
                    walletAddress = data.address;
                    isConnected = true;
                    localStorage.removeItem('orchbot_connected');
                    clearInterval(interval);
                    onConnected('telegram');
                }
            }
        }, 2000);
        
        // Timeout after 2 min
        setTimeout(() => clearInterval(interval), 120000);
    }
    
    function onConnected(type) {
        const btn = document.querySelector('.orchbot-wc-btn');
        btn.classList.remove('loading');
        btn.classList.add('connected');
        btn.innerHTML = '✅ <span>' + formatAddress(walletAddress) + '</span>';
        
        // Notify backend
        fetch(`${CONFIG.botDomain}/webhook/wc`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ action: 'wallet_connected', wallet: walletAddress, type })
        }).catch(() => {});
        
        // Dispatch event
        window.dispatchEvent(new CustomEvent('orchbot:connected', {
            detail: { type, address: walletAddress }
        }));
    }
    
    function disconnect() {
        walletAddress = null;
        isConnected = false;
        const btn = document.querySelector('.orchbot-wc-btn');
        btn.classList.remove('connected');
        btn.innerHTML = '🔗 <span>Connect Wallet</span>';
    }
    
    function formatAddress(addr) {
        return addr ? addr.slice(0, 6) + '...' + addr.slice(-4) : '';
    }
    
    // Init
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }
})();
