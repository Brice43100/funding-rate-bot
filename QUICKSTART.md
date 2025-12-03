# 🚀 Quick Start Guide

## Step 1: Get Hyperliquid Testnet Credentials

1. Visit: https://app.hyperliquid-testnet.xyz
2. Connect or create a wallet (MetaMask, WalletConnect, etc.)
3. Request testnet funds from the faucet
4. Export your private key from your wallet settings
5. Copy your wallet address

> ⚠️ **NEVER use your mainnet private key!** Create a new wallet just for testnet.

## Step 2: Configure the Bot

Edit the `.env` file in the project root:

```env
HYPERLIQUID_TESTNET=true
HYPERLIQUID_PRIVATE_KEY=0x1234...your_private_key_here
HYPERLIQUID_WALLET_ADDRESS=0xabcd...your_wallet_address_here

INITIAL_CAPITAL=1000
MIN_FUNDING_RATE=0.0001
MAX_POSITION_SIZE_PCT=0.30
STOP_LOSS_PCT=0.10
TRADING_PAIRS=BTC,ETH,SOL
FLASK_PORT=5000
```

## Step 3: Install Dependencies

Open PowerShell/Terminal in the project folder:

```bash
# Activate virtual environment
.\venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## Step 4: Test Connection

```bash
python tests/test_connection.py
```

You should see:
- ✅ Client initialized
- ✅ Found trading pairs
- ✅ Retrieved funding rates for BTC/ETH/SOL
- ✅ Retrieved prices
- ✅ Account state retrieved

## Step 5: Run the Bot

```bash
python src/main.py
```

You should see:
```
🚀 INITIALIZING FUNDING RATE ARBITRAGE BOT
✅ All components initialized successfully!
🚀 ARBITRAGE ENGINE STARTED
🌐 Starting web dashboard on http://localhost:5000
✅ Bot is now running!
```

## Step 6: Access Dashboard

Open your browser to: **http://localhost:5000**

You'll see:
- 💰 Portfolio summary cards
- 📊 Live funding rate charts
- 📍 Open positions (none initially)
- 📜 Trade history

## What Happens Next?

The bot will:
1. **Monitor** funding rates for BTC, ETH, SOL every 30 seconds
2. **Detect** opportunities when funding rate > 0.01%
3. **Execute** trades automatically (simulated in testnet mode)
4. **Track** all positions and P&L
5. **Update** the dashboard in real-time

## Troubleshooting

### "Configuration validation failed"
- Check your `.env` file has the correct private key and wallet address
- Make sure there are no extra spaces or quotes

### "WebSocket connection failed"
- Check your internet connection
- Verify Hyperliquid testnet is accessible
- Try restarting the bot

### "No trades executing"
- Funding rates may be below 0.01% threshold
- This is normal - wait for market conditions to improve
- Check the dashboard to see current funding rates

## Monitoring the Bot

Watch the console output for:
- `💡 OPPORTUNITY FOUND` - Bot detected a trading opportunity
- `✅ Trade executed` - Position opened
- `💰 Closed position` - Position closed with P&L

## Stopping the Bot

Press `Ctrl+C` in the terminal. The bot will:
1. Stop the arbitrage engine
2. Display final portfolio summary
3. Shut down gracefully

---

**You're all set! The bot is ready to trade. 🚀**
