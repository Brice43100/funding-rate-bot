"""
Configuration management for the Funding Rate Arbitrage Bot.
Loads settings from environment variables and provides centralized config access.
"""

import os
from dotenv import load_dotenv
from typing import List

# Load environment variables
load_dotenv()

class Config:
    """Centralized configuration for the trading bot."""
    
    # Hyperliquid Settings
    HYPERLIQUID_TESTNET: bool = os.getenv('HYPERLIQUID_TESTNET', 'true').lower() == 'true'
    HYPERLIQUID_PRIVATE_KEY: str = os.getenv('HYPERLIQUID_PRIVATE_KEY', '')
    HYPERLIQUID_WALLET_ADDRESS: str = os.getenv('HYPERLIQUID_WALLET_ADDRESS', '')
    
    # Simulation Mode
    SIMULATION_MODE: bool = os.getenv('SIMULATION_MODE', 'false').lower() == 'true'
    
    # API Endpoints
    HYPERLIQUID_MAINNET_API: str = "https://api.hyperliquid.xyz"
    HYPERLIQUID_TESTNET_API: str = "https://api.hyperliquid-testnet.xyz"
    
    @property
    def HYPERLIQUID_API_URL(self) -> str:
        """Get the appropriate API URL based on testnet setting."""
        return self.HYPERLIQUID_TESTNET_API if self.HYPERLIQUID_TESTNET else self.HYPERLIQUID_MAINNET_API
    
    # Trading Parameters
    INITIAL_CAPITAL: float = float(os.getenv('INITIAL_CAPITAL', '1000'))
    MIN_FUNDING_RATE: float = float(os.getenv('MIN_FUNDING_RATE', '0.0001'))  # 0.01%
    MAX_POSITION_SIZE_PCT: float = float(os.getenv('MAX_POSITION_SIZE_PCT', '0.30'))  # 30%
    STOP_LOSS_PCT: float = float(os.getenv('STOP_LOSS_PCT', '0.10'))  # 10%
    
    # Trading Pairs
    TRADING_PAIRS: List[str] = os.getenv('TRADING_PAIRS', 'BTC,ETH,SOL').split(',')
    
    # Web Dashboard
    FLASK_PORT: int = int(os.getenv('FLASK_PORT', '5000'))
    FLASK_DEBUG: bool = os.getenv('FLASK_DEBUG', 'false').lower() == 'true'
    
    # Database
    DATABASE_PATH: str = os.getenv('DATABASE_PATH', 'database/trading.db')
    
    # Logging
    LOG_LEVEL: str = os.getenv('LOG_LEVEL', 'INFO')
    
    # Risk Management
    @property
    def MAX_POSITION_SIZE(self) -> float:
        """Calculate maximum position size in USD."""
        return self.INITIAL_CAPITAL * self.MAX_POSITION_SIZE_PCT
    
    @property
    def STOP_LOSS_THRESHOLD(self) -> float:
        """Calculate stop-loss threshold in USD."""
        return self.INITIAL_CAPITAL * self.STOP_LOSS_PCT
    
    # Auto-Close Settings
    MIN_FUNDING_RATE_TO_HOLD: float = float(os.getenv('MIN_FUNDING_RATE_TO_HOLD', '0.00005'))  # 0.005% (5.5% APR)
    MAX_POSITION_HOLD_TIME: int = int(os.getenv('MAX_POSITION_HOLD_TIME', str(24 * 3600)))  # 24 hours in seconds
    PROFIT_TARGET_PCT: float = float(os.getenv('PROFIT_TARGET_PCT', '0.001'))  # 0.1% profit target
    CLOSE_ON_NEGATIVE_FUNDING: bool = os.getenv('CLOSE_ON_NEGATIVE_FUNDING', 'true').lower() == 'true'
    
    # Leverage Settings
    DEFAULT_LEVERAGE = {
        'BTC': 3,   # 3x leverage (conservative)
        'ETH': 3,   # 3x leverage (conservative)
        'SOL': 2    # 2x leverage (more volatile, lower leverage)
    }
    MAX_LEVERAGE: int = 10  # Safety limit
    LIQUIDATION_BUFFER_PCT: float = 0.20  # Close at 20% before actual liquidation
    
    MONITOR_INTERVAL = 5  # secondes entre chaque check (5 = très réactif)
    
    # Telegram Notifications
    TELEGRAM_BOT_TOKEN: str = os.getenv('TELEGRAM_BOT_TOKEN', '8513142398:AAEL2eyyeU39D4eYoIfHOeZKUEJqQnbwVP8')
    TELEGRAM_CHAT_ID: str = os.getenv('TELEGRAM_CHAT_ID', '5995314365')
    TELEGRAM_ENABLED: bool = os.getenv('TELEGRAM_ENABLED', 'true').lower() == 'true'
    
    # Notification Preferences
    NOTIFY_ON_OPEN: bool = os.getenv('NOTIFY_ON_OPEN', 'true').lower() == 'true'
    NOTIFY_ON_CLOSE: bool = os.getenv('NOTIFY_ON_CLOSE', 'true').lower() == 'true'
    NOTIFY_ON_LIQUIDATION_RISK: bool = os.getenv('NOTIFY_ON_LIQUIDATION_RISK', 'true').lower() == 'true'
    NOTIFY_ON_PROFIT_TARGET: bool = os.getenv('NOTIFY_ON_PROFIT_TARGET', 'true').lower() == 'true'
    NOTIFY_ON_AUTO_CLOSE: bool = os.getenv('NOTIFY_ON_AUTO_CLOSE', 'true').lower() == 'true'
    
    def validate(self) -> bool:
        """Validate configuration settings."""
        # In simulation mode, API credentials are optional
        if not self.SIMULATION_MODE:
            if not self.HYPERLIQUID_PRIVATE_KEY:
                print("[WARNING]  WARNING: HYPERLIQUID_PRIVATE_KEY not set")
                return False
            
            if not self.HYPERLIQUID_WALLET_ADDRESS:
                print("[WARNING]  WARNING: HYPERLIQUID_WALLET_ADDRESS not set")
                return False
        
        if self.INITIAL_CAPITAL <= 0:
            print("[WARNING]  ERROR: INITIAL_CAPITAL must be positive")
            return False
        
        if not (0 < self.MAX_POSITION_SIZE_PCT <= 1):
            print("[WARNING]  ERROR: MAX_POSITION_SIZE_PCT must be between 0 and 1")
            return False
        
        return True
    
    def display(self):
        """Display current configuration (without sensitive data)."""
        print("\n" + "="*60)
        print("[BOT] FUNDING RATE ARBITRAGE BOT - CONFIGURATION")
        print("="*60)
        
        if self.SIMULATION_MODE:
            print(f"Mode:              [SIMULATION] SIMULATION MODE (No real API connection)")
        else:
            print(f"Mode:              {'[TEST] TESTNET' if self.HYPERLIQUID_TESTNET else '[LIVE] MAINNET'}")
            print(f"API URL:           {self.HYPERLIQUID_API_URL}")
        
        print(f"Initial Capital:   ${self.INITIAL_CAPITAL:,.2f}")
        print(f"Min Funding Rate:  {self.MIN_FUNDING_RATE*100:.3f}% ({self.MIN_FUNDING_RATE*3*365*100:.1f}% APR)")
        print(f"Max Position Size: ${self.MAX_POSITION_SIZE:,.2f} ({self.MAX_POSITION_SIZE_PCT*100:.0f}%)")
        print(f"Stop Loss:         ${self.STOP_LOSS_THRESHOLD:,.2f} ({self.STOP_LOSS_PCT*100:.0f}%)")
        print(f"Trading Pairs:     {', '.join(self.TRADING_PAIRS)}")
        print(f"Dashboard Port:    {self.FLASK_PORT}")
        print("="*60 + "\n")

# Global config instance
config = Config()
