"""
Simulated Hyperliquid Client for testing without real API connection.
Generates realistic funding rates and price data.
"""

import asyncio
import random
from typing import Dict, List, Optional, Callable
from datetime import datetime

class SimulatedHyperliquidClient:
    """Simulated client that generates realistic market data."""
    
    def __init__(self, api_url: str, private_key: str = None, is_testnet: bool = True):
        """Initialize simulated client."""
        self.api_url = api_url
        self.is_testnet = is_testnet
        self.address = "0xSimulated1234567890abcdef"
        self.account = None
        
        # WebSocket simulation
        self.ws = None
        self.ws_connected = True
        
        # Callbacks
        self.funding_rate_callbacks: List[Callable] = []
        self.price_callbacks: List[Callable] = []
        
        # Simulated data - HYPER ACTIVE MODE
        # Generating high funding rates to trigger trades immediately
        self.latest_funding_rates: Dict[str, float] = {
            'BTC': 0.0005,   # 0.05% per 8h = ~54% APR (High!)
            'ETH': 0.0008,   # 0.08% per 8h = ~87% APR (Very High!)
            'SOL': 0.0012    # 0.12% per 8h = ~131% APR (Extreme!)
        }
        
        self.latest_prices: Dict[str, float] = {
            'BTC': 95000.0,
            'ETH': 3500.0,
            'SOL': 180.0
        }
        
        # Track time for realistic rate changes
        self.last_rate_update = 0
        self.rate_trend = {pair: 1 for pair in self.latest_funding_rates}  # 1 = up, -1 = down
        
        print(f"[OK] Simulated Hyperliquid client initialized ({'TESTNET' if is_testnet else 'MAINNET'})")
        print(f"   Mode: SIMULATION (no real API connection)")
        masked_address = f"{self.address[:6]}...{self.address[-4:]}"
        print(f"   Wallet: {masked_address}")
        print(f"   [INFO] Simulation uses HYPER-ACTIVE funding rates for testing")
    
    async def _post(self, endpoint: str, data: Dict) -> Dict:
        """Simulate POST request."""
        await asyncio.sleep(0.1)  # Simulate network delay
        return {"status": "simulated"}
    
    async def get_meta(self) -> Dict:
        """Get simulated exchange metadata."""
        return {
            "universe": [
                {"name": "BTC", "szDecimals": 5},
                {"name": "ETH", "szDecimals": 4},
                {"name": "SOL", "szDecimals": 1}
            ]
        }
    
    async def get_user_state(self, address: Optional[str] = None) -> Dict:
        """Get simulated user account state."""
        return {
            "marginSummary": {
                "accountValue": "1000.00"
            },
            "assetPositions": []
        }
    
    async def get_funding_rates(self) -> Dict[str, float]:
        """Get simulated funding rates with HIGH VOLATILITY."""
        import time
        current_time = time.time()
        
        # Update rates every 5 seconds (fast!)
        if current_time - self.last_rate_update < 5:
            return self.latest_funding_rates.copy()
        
        self.last_rate_update = current_time
        
        for pair in self.latest_funding_rates:
            current_rate = self.latest_funding_rates[pair]
            
            # Always keep rates high for testing
            # Random walk with mean reversion to high positive rates
            target_rate = 0.0008 # 0.08% target
            
            # Move 10% towards target + random noise
            noise = random.uniform(-0.0001, 0.0001)
            new_rate = current_rate + (target_rate - current_rate) * 0.1 + noise
            
            # Ensure positive
            self.latest_funding_rates[pair] = max(0.0001, new_rate)
            
        return self.latest_funding_rates.copy()
    
    async def get_mark_price(self, symbol: str) -> Optional[float]:
        """Get simulated mark price with realistic volatility."""
        if symbol not in self.latest_prices:
            return None
        
        # Realistic volatility (±0.01% per update, ~0.5% per hour)
        base_price = self.latest_prices[symbol]
        variation = random.uniform(-0.0001, 0.0001)
        new_price = base_price * (1 + variation)
        
        self.latest_prices[symbol] = new_price
        return new_price
    
    async def get_all_prices(self) -> Dict[str, float]:
        """Get simulated prices for all symbols."""
        prices = {}
        for symbol in self.latest_prices:
            prices[symbol] = await self.get_mark_price(symbol)
        return prices
    
    async def place_order(self, symbol: str, is_buy: bool, size: float, 
                         price: Optional[float] = None, 
                         reduce_only: bool = False) -> Dict:
        """Simulate order placement."""
        await asyncio.sleep(0.2)  # Simulate order processing
        
        return {
            "status": "ok",
            "response": {
                "type": "order",
                "data": {
                    "statuses": [{
                        "filled": {
                            "totalSz": str(size),
                            "avgPx": str(price or self.latest_prices.get(symbol, 0))
                        }
                    }]
                }
            }
        }
    
    async def cancel_all_orders(self, symbol: Optional[str] = None):
        """Simulate order cancellation."""
        await asyncio.sleep(0.1)
        return {"status": "ok"}
    
    async def close_position(self, symbol: str):
        """Simulate position closing."""
        await asyncio.sleep(0.2)
        return {"status": "ok"}
    
    async def connect_websocket(self):
        """Simulate WebSocket connection."""
        self.ws_connected = True
        print("[OK] WebSocket connected (simulated)")
        
        # Start simulated data updates
        asyncio.create_task(self._simulate_updates())
    
    async def _simulate_updates(self):
        """Simulate periodic data updates."""
        while self.ws_connected:
            # Update funding rates every 30 seconds
            await asyncio.sleep(30)
            
            funding_rates = await self.get_funding_rates()
            for symbol, rate in funding_rates.items():
                for callback in self.funding_rate_callbacks:
                    await callback(symbol, rate)
            
            # Update prices every 5 seconds
            for i in range(6):
                await asyncio.sleep(5)
                prices = await self.get_all_prices()
                for symbol, price in prices.items():
                    for callback in self.price_callbacks:
                        await callback(symbol, price)
    
    async def _subscribe_channels(self):
        """Simulate channel subscription."""
        pass
    
    async def _ws_listener(self):
        """Simulate WebSocket listener."""
        pass
    
    async def _handle_ws_message(self, data: Dict):
        """Simulate WebSocket message handling."""
        pass
    
    def on_funding_rate_update(self, callback: Callable):
        """Register callback for funding rate updates."""
        self.funding_rate_callbacks.append(callback)
    
    def on_price_update(self, callback: Callable):
        """Register callback for price updates."""
        self.price_callbacks.append(callback)
    
    def clear_callbacks(self):
        """Clear all registered callbacks to prevent accumulation."""
        self.funding_rate_callbacks.clear()
        self.price_callbacks.clear()
    
    async def disconnect(self):
        """Disconnect WebSocket."""
        self.ws_connected = False
        print("[OK] WebSocket disconnected (simulated)")

    async def get_current_price(self, symbol: str) -> float:
        """Get current price for a symbol."""
        prices = await self.get_all_prices()
        return prices.get(symbol, 0.0)

    async def get_all_mids(self) -> Dict[str, str]:
        """Simulate all mids (prices as strings for compatibility)."""
        prices = await self.get_all_prices()
        return {symbol: str(price) for symbol, price in prices.items()}
    
    # Override get_user_state if it was already defined differently or add if missing
    # (Checking previous code, get_user_state was defined at line 68 but returned minimal data)
    # Let's ensure it returns what's needed if called again or if the previous one was insufficient.
    # Actually, get_user_state is already defined at line 68. Let's just add get_positions if it's missing there.
    # But wait, get_user_state at line 68 returns 'assetPositions': [].
    # The ArbitrageEngine might call self.client.get_positions() ? No, it usually uses PositionManager.
    # But let's add get_positions just in case.

    async def get_positions(self) -> List[Dict]:
        """Simulate empty positions (direct client call)."""
        return []
