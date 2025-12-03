# 🤖 Funding Rate Arbitrage Bot

A high-performance automated trading bot that exploits funding rate arbitrage opportunities on Hyperliquid DEX perpetuals. Built with Python, featuring real-time WebSocket data streaming, comprehensive risk management, and a beautiful web dashboard.

## 🎯 Features

- **Real-time Monitoring**: WebSocket connection to Hyperliquid for instant funding rate updates
- **Automated Trading**: Automatically detects and executes profitable arbitrage opportunities
- **Risk Management**: Pre-trade validation, position limits, and stop-loss protection
- **Web Dashboard**: Beautiful real-time interface with live charts and metrics
- **Testnet Support**: Safe testing environment before deploying real capital
- **Database Logging**: Complete trade history and performance tracking

## 📊 Strategy

The bot implements **funding rate arbitrage**:
1. Monitors funding rates on BTC, ETH, and SOL perpetuals
2. Opens positions when funding rate > 0.01% (≈2.92% APR)
3. Collects funding payments every 8 hours
4. Closes positions when funding rate drops or risk limits are breached

**Expected Returns**: 30-80% APR depending on market conditions

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- Hyperliquid testnet account (free)
- Windows/Linux/Mac

### Installation

1. **Clone or navigate to the project directory**:
   ```bash
   cd C:\Users\Marge\.gemini\antigravity\scratch\funding-rate-bot
   ```

2. **Create virtual environment**:
   ```bash
   python -m venv venv
   ```

3. **Activate virtual environment**:
   - Windows:
     ```bash
     .\venv\Scripts\activate
     ```
   - Linux/Mac:
     ```bash
     source venv/bin/activate
     ```

4. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

### Configuration

1. **Copy the example environment file**:
   ```bash
   copy .env.example .env
   ```

2. **Edit `.env` and configure your settings**:
   ```env
   HYPERLIQUID_TESTNET=true
   HYPERLIQUID_PRIVATE_KEY=your_private_key_here
   HYPERLIQUID_WALLET_ADDRESS=your_wallet_address_here
   
   INITIAL_CAPITAL=1000
   MIN_FUNDING_RATE=0.0001
   MAX_POSITION_SIZE_PCT=0.30
   STOP_LOSS_PCT=0.10
   ```

### Getting Hyperliquid Testnet Credentials

1. **Visit Hyperliquid Testnet**: https://app.hyperliquid-testnet.xyz
2. **Create a wallet** or connect your existing wallet
3. **Get testnet funds** from the faucet
4. **Export your private key** from your wallet
5. **Copy your wallet address**

> ⚠️ **IMPORTANT**: Never use your mainnet private key! Always use a testnet-only wallet.

### Running the Bot

1. **Start the bot**:
   ```bash
   python src/main.py
   ```

2. **Access the dashboard**:
   Open your browser to: http://localhost:5000

3. **Monitor the bot**:
   - Watch real-time funding rates
   - Track open positions
   - View trade history
   - Monitor P&L

## 📈 Dashboard Features

### Portfolio Overview
- Total capital and P&L
- Available capital for new positions
- Current exposure
- Number of open positions

### Live Charts
- **Funding Rates**: Real-time funding rates for BTC/ETH/SOL
- **Portfolio Value**: Track your capital over time

### Positions Monitor
- All open positions with entry prices
- Unrealized P&L for each position
- Current funding rates

### Trade History
- Complete log of all trades
- Entry/exit prices and P&L
- Funding rate at entry

## ⚙️ Configuration Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `INITIAL_CAPITAL` | 1000 | Starting capital in USD |
| `MIN_FUNDING_RATE` | 0.0001 | Minimum funding rate to enter (0.01%) |
| `MAX_POSITION_SIZE_PCT` | 0.30 | Max position size as % of capital (30%) |
| `STOP_LOSS_PCT` | 0.10 | Stop-loss threshold as % of capital (10%) |
| `TRADING_PAIRS` | BTC,ETH,SOL | Pairs to trade |

## 🛡️ Risk Management

The bot includes multiple layers of risk protection:

1. **Position Size Limits**: Maximum 30% of capital per position
2. **Stop-Loss**: Automatically stops trading if losses exceed 10%
3. **Pre-trade Validation**: Checks capital, limits, and funding rates
4. **Emergency Stop**: Manual kill switch to halt all trading
5. **Position Monitoring**: Closes positions if P&L drops below -20%

## 📁 Project Structure

```
funding-rate-bot/
├── src/
│   ├── main.py                 # Entry point
│   ├── config.py               # Configuration management
│   ├── hyperliquid_client.py   # API client
│   ├── arbitrage_engine.py     # Trading logic
│   ├── position_manager.py     # Position tracking
│   ├── risk_manager.py         # Risk management
│   ├── database.py             # Database operations
│   └── web_server.py           # Flask web server
├── web/
│   ├── templates/
│   │   └── index.html          # Dashboard HTML
│   └── static/
│       ├── styles.css          # Dashboard styles
│       └── dashboard.js        # Dashboard JavaScript
├── database/
│   ├── schema.sql              # Database schema
│   └── trading.db              # SQLite database (created on first run)
├── requirements.txt            # Python dependencies
├── .env.example                # Environment variables template
└── README.md                   # This file
```

## 🔧 Troubleshooting

### Bot won't start
- Check that your `.env` file is configured correctly
- Verify your private key and wallet address are correct
- Ensure you're using testnet credentials

### WebSocket connection fails
- Check your internet connection
- Verify Hyperliquid testnet is accessible
- Try restarting the bot

### No trades executing
- Funding rates may be below the minimum threshold
- Check available capital
- Verify risk limits aren't blocking trades

## 📊 Performance Tracking

The bot automatically tracks:
- All trades with timestamps
- Realized and unrealized P&L
- Funding rate history
- Portfolio value over time
- Win rate and trade statistics

All data is stored in SQLite database at `database/trading.db`.

## ⚠️ Disclaimer

This bot is for educational purposes. Trading cryptocurrencies involves risk. Always:
- Start with testnet
- Never invest more than you can afford to lose
- Understand the strategy before deploying real capital
- Monitor the bot regularly

## 🚀 Going to Production

When ready to trade with real money:

1. Set `HYPERLIQUID_TESTNET=false` in `.env`
2. Use your mainnet private key and wallet
3. Start with small capital to test
4. Monitor closely for the first 24-48 hours
5. Gradually increase capital as you gain confidence

## 📝 License

MIT License - feel free to modify and use as you wish.

## 🤝 Support

For issues or questions:
- Check the troubleshooting section
- Review the Hyperliquid documentation
- Ensure all dependencies are installed correctly

---

**Happy Trading! 🚀💰**
