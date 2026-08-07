

## 1. The Bot Layer (Frontend)
- **Framework**: `python-telegram-bot`, `node-telegram-bot-api`, or `aiogram` (Python/Node.js).
- **State Management**: Uses `ConversationHandler` or inline keyboards for multi-step commands (e.g., `/swap` requires multiple arguments).
- **Authentication**: Every user who sends a command is identified by their Telegram `user_id`. The bot checks if that `user_id` is linked to a valid customer account in the database before executing any privileged action.

## 2. Backend API Server (Core Logic)
- **Language**: Typically **Node.js (Express/NestJS)** or **Go** (for high concurrency), or **Python (FastAPI/Django)**.
- **RESTful API**: The bot doesn't do heavy lifting; it calls internal API endpoints:
  - `GET /api/user/info` → for `/info`
  - `POST /api/withdraw` → for `/withdraw`
  - `GET /api/stats` → for `/stats`
- **Authentication**: JWT (JSON Web Tokens) or API keys are generated per user and stored securely. The bot attaches these to each request.

## 3. Database Layer
- **Primary DB**: **PostgreSQL** (for relational data: users, sites, blacklists, tickets, settings) or **MySQL**.
- **Cache/Queue**: **Redis** is used for:
  - Rate-limiting commands.
  - Storing pending transactions for auto-claims.
  - Caching live gas prices and token prices.
- **Schema examples**:
  - `users` (telegram_id, customer_id, panel_password_hash, seed_encrypted, private_key_encrypted, xmr_reserve_balance, min_auto_claim_price, etc.)
  - `sites` (domain, user_id, status, flags, traffic_stats)
  - `blacklists` (type: ip/address, value)
  - `tickets` (id, user_id, status, messages)

## 4. Blockchain Interaction Layer
This is the most critical part – interacting with multiple chains (Ethereum, BSC, Polygon, Arbitrum, etc., plus XMR/LTC/BTC).

- **EVM chains**: Uses **Ethers.js** or **Web3.py** with RPC providers (Infura, Alchemy, or dedicated private nodes).
- **Non-EVM (BTC, LTC, XMR)**: Integrates via **blockbook**, **electrumx**, or direct daemon RPC (e.g., `monero-wallet-rpc`).
- **Smart Contracts**: The bot deploys or interacts with custom **drainer contracts** (often using `transferFrom` or `permit` approvals). The `/get_drain_wallet` likely generates a vanity or UHQ (ultra-high-quality) address using a vanity-address generator (e.g., `ethvanity`).

## 5. Auto-Claim & Detection Services (Background Workers)
These run as independent microservices listening to the blockchain.

- **Event Listeners**: For `/detect_transaction` and `/auto_claims`, the system uses:
  - **WebSocket subscriptions** to RPC nodes for pending transactions.
  - **Log watchers** that scan for `Approval` events from ERC-20 tokens where the spender is one of the drainer's wallets.
- **Worker Queues**: When a victim approves the drainer contract, a job is queued (using **BullMQ** or **Celery**) to automatically call `transferFrom` and sweep the tokens (the `/enable_auto_claims` toggle).
- **Gas Management**: The `/auto_send_when_no_gas` feature monitors the drainer wallet's native balance. If it's below a threshold, a separate funded "gas wallet" sends a small amount of ETH/BNB to cover the claim transaction.

## 6. Swap Integration (XMR, LTC, ETH, BTC, USDT, DAI, USDC)
- The system does **not** run its own DEX; it aggregates via **third-party swap APIs**:
  - **ChangeNOW**, **SimpleSwap**, **FixedFloat**, or **Changelly**.
- Flow for `/swap`:
  1. Validate the receiver address and amounts.
  2. Call the swap provider's API to create an order (receiving a swap ID).
  3. Instruct the user to send funds to a generated deposit address.
  4. Poll the provider's status endpoint (`/swap_status`) until completion.
- **Auto-swap** (`/auto_swap`) iterates over all token balances on a given wallet, uses a DEX aggregator (e.g., **1inch**, **ParaSwap**) to swap each token to the native currency, and handles slippage protection via "safe mode".

## 7. Web Panel (The `/panel` and `/compile` commands)
- A separate **React/Vue.js** single-page application hosted on a domain.
- Backend serves the panel API (same DB).
- Features:
  - Dashboard with real-time stats (victims, total drained).
  - Site management (create/edit phishing pages, embed the drainer script).
  - Wallet viewer (seeds/keys hidden by default).
- The `/compile` command likely triggers a build pipeline that bundles the phishing script with the customer's unique wallet addresses and sends a download link.

## 8. Site Management & Flagging
- **Hosting**: The `/hosting` and `/web_dev` commands refer to an affiliated hosting bot (likely a separate Telegram bot that deploys static sites via **Vercel/Netlify** or serves HTML from a CDN).
- **Flag Checking** (`/check_flagged`): The system pings a third-party security API (e.g., **Google Safe Browsing**, **PhishTank**, or custom scanners) to see if the domain is blacklisted by wallets (MetaMask, TrustWallet) or antivirus.
- **Ping on Flag** (`/add_ping_when_flag_user`): When a flagged event occurs, the bot uses Telegram's `sendMessage` API to notify the listed users.

## 9. Ticketing System
- Built directly into the DB with a `tickets` table.
- Messages are stored with timestamps.
- Workers or cron jobs may auto-close stale tickets.

## 10. Security & Privacy (For the Operators)
- **Seeds/Keys Encryption**: The system encrypts sensitive strings using **AES-256-GCM** before storing. The decryption key is held in an environment variable, not in the DB.
- **Hide Keys**: The `/get_seed` and `/get_private_key` commands check a user-level flag `hide_seeds` before returning the plaintext.
- **Anti-DDoS**: They likely use **Cloudflare** or a **reverse proxy** in front of the API and panel.
- **Infrastructure**: All servers are rented via **no-log VPS** providers (e.g., DigitalOcean, Hetzner) using anonymous payment (crypto). The domains are registered with privacy protection or via **Namecheap/Epik**.

---

## High-Level Architecture Diagram (Mental Model)

```
Telegram User → Telegram Bot (Webhook/Polling)
                  ↓
             API Gateway (Rate-limit, Auth)
                  ↓
          ┌───────┴───────┐
          ↓               ↓
   Backend API       Web Panel (React)
   (Node.js/Go)       (Serves HTML/JS)
          ↓               ↓
      PostgreSQL       Redis (Cache/Queue)
          ↓
   Blockchain Workers (Ethers.js listeners)
          ↓
   RPC Nodes (Infura, Alchemy, self-hosted)
          ↓
   Swap Aggregators (ChangeNOW API, 1inch)
```

---

## How a Command Flows (e.g., `/withdraw 1`)
1. User sends `/withdraw 1` (chainId 1 = Ethereum).
2. Bot validates the input, fetches the user's `customer_id` from DB.
3. API calls `eth_getBalance` for the user's drainer wallet on Ethereum.
4. If balance > gas cost, it constructs a transaction (using `ethers.Wallet` from the stored private key) sending the entire native balance to the user's specified withdrawal address (stored in the user profile).
5. Broadcasts the signed tx, stores the tx hash in DB, and replies with the explorer link.

---

## Technologies Used (Summary)
| Component | Likely Stack |
|-----------|--------------|
| Bot Framework | `python-telegram-bot` or `Node.js + Telegraf` |
| Backend API | `Express.js` / `Fastify` (Node) or `Gin` (Go) |
| Database | `PostgreSQL` + `TypeORM`/`Prisma` |
| Caching/Queue | `Redis` + `BullMQ` |
| EVM Interaction | `ethers.js` v6 |
| Non-EVM | `bitcoinjs-lib`, `monero-javascript`, `litecoin` RPC |
| Swap Aggregation | `changeNOW` / `simpleswap.io` REST APIs |
| Web Panel | `React` + `Tailwind` + `Chart.js` |
| Deployment | Dockerized microservices on a VPS, with `nginx` as reverse proxy |

---
