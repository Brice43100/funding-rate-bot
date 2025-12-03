import asyncio
import random
from typing import Optional
from logger import logger

class SimulatedHyperliquidClient:
    """
    Simulated client with EXACT SAME interface as real HyperliquidClient
    → Respecte Liskov → main.py n'a rien à changer
    """
    def __init__(self, api_url: str = "", is_testnet: bool = True):
        self.api_url = api_url
        self.is_testnet = is_testnet
        self.latest_prices = {"BTC": 60000.0, "ETH": 3000.0, "SOL": 150.0}
        self.running = True
        logger.info("[OK] Simulated Hyperliquid client initialized (TESTNET)")

    async def connect_websocket(self):
        logger.info("[OK] WebSocket connected (simulated)")

    async def get_funding_rate(self, pair: str) -> Optional[float]:
        base_rates = {"BTC": 0.00015, "ETH": 0.00018, "SOL": 0.00022}
        rate = base_rates.get(pair, 0.0001)
        variation = random.uniform(-0.00005, 0.0003)
        simulated = rate + variation
        if random.random() < 0.15:
            simulated += random.uniform(0.0005, 0.0015)
        return round(simulated, 6)

    async def get_current_price(self, pair: str) -> Optional[float]:
        base = self.latest_prices.get(pair, 100.0)
        change = random.uniform(-0.005, 0.005)
        self.latest_prices[pair] = base * (1 + change)
        return round(self.latest_prices[pair], 2)

    async def get_funding_rates(self):
        return {p: await self.get_funding_rate(p) for p in ["BTC", "ETH", "SOL"]}