#!/bin/bash
# Orchbot VPS Deployment Script
# Run as: sudo ./setup.sh

set -e

echo "🔧 Orchbot VPS Setup"
echo "===================="

# Variables - EDIT THESE
DOMAIN="your-domain.com"
EMAIL="admin@your-domain.com"
USER="orchbot"
INSTALL_DIR="/var/www/orchbot"
BOT_DIR="/opt/orchbot"

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
NC='\033[0m'

log() { echo -e "${GREEN}[+]${NC} $1"; }
error() { echo -e "${RED}[-]${NC} $1"; exit 1; }

# Check if running as root
if [ "$EUID" -ne 0 ]; then
    error "Please run as: sudo ./setup.sh"
fi

# Update system
log "Updating system packages..."
apt update && apt upgrade -y

# Install dependencies
log "Installing dependencies..."
apt install -y \
    python3 python3-pip python3-venv \
    nodejs npm \
    nginx certbot python3-certbot-nginx \
    git curl ufw fail2ban

# Create user
log "Creating user: $USER"
if ! id "$USER" &>/dev/null; then
    useradd -m -s /bin/bash $USER
fi

# Create directories
log "Creating directories..."
mkdir -p $INSTALL_DIR
mkdir -p $BOT_DIR
mkdir -p /var/log/orchbot

# Clone/Update code (from git or local copy)
log "Deploying application..."
if [ -d "/workspace/project/Orchbot" ]; then
    # Local copy (in container)
    cp -r /workspace/project/Orchbot/* $BOT_DIR/
else
    # Clone from git
    git clone https://github.com/lackx741-tech/Orchbot.git $BOT_DIR
fi

chown -R $USER:$USER $BOT_DIR

# Python virtual environment
log "Setting up Python environment..."
cd $BOT_DIR
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
pip install fastapi uvicorn gunicorn

# Create .env file
log "Creating .env file..."
cat > $BOT_DIR/.env << EOF
TELEGRAM_BOT_TOKEN=your_bot_token_here
DATABASE_URL=sqlite+aiosqlite:///$BOT_DIR/orchbot.db
ETHEREUM_RPC_URL=https://eth.llamarpc.com
ARBITRUM_RPC_URL=https://arb1.arbitrum.io/rpc
POLYGON_RPC_URL=https://polygon-rpc.com
OPTIMISM_RPC_URL=https://mainnet.optimism.io
BASE_RPC_URL=https://mainnet.base.org
LOG_LEVEL=INFO
EOF

chown $USER:$USER $BOT_DIR/.env
chmod 600 $BOT_DIR/.env

# Web Integration
log "Deploying web integration..."
cp -r $BOT_DIR/web-integration $INSTALL_DIR/
chown -R www-data:www-data $INSTALL_DIR

# Node.js webhook server
log "Setting up webhook server..."
cd $BOT_DIR/web-integration
npm init -y
npm install express
cp webhook-server.js $BOT_DIR/

# Systemd services
log "Creating systemd services..."

# Python bot service
cat > /etc/systemd/system/orchbot-bot.service << EOF
[Unit]
Description=Orchbot Telegram Bot
After=network.target

[Service]
Type=simple
User=$USER
WorkingDirectory=$BOT_DIR
Environment=PATH=$BOT_DIR/venv/bin
ExecStart=$BOT_DIR/venv/bin/python -m uvicorn main:app --host 0.0.0.0 --port 8000
Restart=always
RestartSec=5
StandardOutput=append:/var/log/orchbot/bot.log
StandardError=append:/var/log/orchbot/bot-error.log

[Install]
WantedBy=multi-user.target
EOF

# Webhook service
cat > /etc/systemd/system/orchbot-webhook.service << EOF
[Unit]
Description=Orchbot Webhook Server
After=network.target

[Service]
Type=simple
User=$USER
WorkingDirectory=$BOT_DIR
Environment=NODE_ENV=production
ExecStart=/usr/bin/node $BOT_DIR/webhook-server.js
Restart=always
RestartSec=5
StandardOutput=append:/var/log/orchbot/webhook.log
StandardError=append:/var/log/orchbot/webhook-error.log

[Install]
WantedBy=multi-user.target
EOF

# Nginx
log "Configuring Nginx..."
cp $BOT_DIR/deploy/nginx.conf /etc/nginx/sites-available/orchbot
sed -i "s/your-domain.com/$DOMAIN/g" /etc/nginx/sites-available/orchbot

# Enable site
ln -sf /etc/nginx/sites-available/orchbot /etc/nginx/sites-enabled/
rm -f /etc/nginx/sites-enabled/default

# Test nginx config
nginx -t

# SSL Certificate (Let's Encrypt)
log "Getting SSL certificate..."
certbot --nginx -d $DOMAIN --non-interactive --agree-tos -m $EMAIL

# Auto-renewal
cat > /etc/cron.d/certbot-renew << EOF
0 0 * * * root certbot renew --quiet
EOF

# Firewall
log "Configuring firewall..."
ufw default deny incoming
ufw default allow outgoing
ufw allow ssh
ufw allow 'Nginx Full'
ufw --force enable

# Start services
log "Starting services..."
systemctl daemon-reload
systemctl enable orchbot-bot
systemctl enable orchbot-webhook
systemctl start orchbot-bot
systemctl start orchbot-webhook
systemctl reload nginx

# Status check
log "Checking services..."
systemctl status orchbot-bot --no-pager
systemctl status orchbot-webhook --no-pager

echo ""
echo "=============================================="
echo -e "${GREEN}✅ Setup Complete!${NC}"
echo "=============================================="
echo ""
echo "Services:"
echo "  - Bot:     systemctl status orchbot-bot"
echo "  - Webhook: systemctl status orchbot-webhook"
echo ""
echo "Logs:"
echo "  - Bot:     tail -f /var/log/orchbot/bot.log"
echo "  - Webhook: tail -f /var/log/orchbot/webhook.log"
echo ""
echo "Wallet Connect Script:"
echo "  https://$DOMAIN/wc-button-injector.js"
echo ""
