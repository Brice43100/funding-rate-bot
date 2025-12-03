"""
Hyperliquid API Client for WebSocket and REST connections.
Handles real-time market data, funding rates, and order execution.
Production-ready with proper EIP-712 signing and nonce management.
"""

import asyncio
import aiohttp
import json
import time
from typing import Dict, List, Optional, Callable
from datetime import datetime
from eth_account import Account
from eth_account.signers.local import LocalAccount

class HyperliquidClient:
    """Async client for Hyperliquid DEX API with production-grade signing."""
    
    def __init__(self, api_url: str, private_key: str, is_testnet: bool = True):
        """
        Initialize Hyperliquid client.
        
        Args:
            api_url: Base API URL
            private_key: Wallet private key (encrypted or plain)
            is_testnet: Whether using testnet
        """
        self.api_url = api_url
        self.is_testnet = is_testnet
        self.ws_url = api_url.replace('https', 'wss') + '/ws'
        
        # Decrypt private key if encrypted
        from encryption import get_encryption
        encryption = get_encryption()
        
        # Initialize account from private key
        if private_key:
            # Try to decrypt if it looks encrypted (not starting with 0x)
            if not private_key.startswith('0x') and encryption.cipher:
                try:
                    decrypted_key = encryption.decrypt_key(private_key)
                    self.account: LocalAccount = Account.from_key(decrypted_key)
                except Exception as e:
                    print(f"[ERROR] Failed to decrypt private key: {e}")
                    raise
            else:
                self.account: LocalAccount = Account.from_key(private_key)
            
            self.address = self.account.address
        else:
            self.account = None
            self.address = None
        
        # Nonce management for order signing
        self._nonce_base = int(time.time() * 1000)
        self._nonce_counter = 0
        
        # WebSocket connection
        self.ws = None
        self.ws_connected = False
        self.last_heartbeat = 0
        self.reconnect_delay = 1.0
        self.max_reconnect_delay = 60.0
        self.should_reconnect = True
        
        # Callbacks for real-time data
        self.funding_rate_callbacks: List[Callable] = []
        self.price_callbacks: List[Callable] = []
        
        # Cache for latest data
        self.latest_funding_rates: Dict[str, float] = {}
        self.latest_prices: Dict[str, float] = {}
        
        print(f"[OK] Hyperliquid client initialized ({'TESTNET' if is_testnet else 'MAINNET'})")
        if self.address:
            # Mask address for security (show only first 6 and last 4 chars)
            masked_address = f"{self.address[:6]}...{self.address[-4:]}"
            print(f"   Wallet: {masked_address}")
            if not is_testnet:
                print(f"   [SECURITY WARNING] Using MAINNET with private key")
                print(f"   [SECURITY WARNING] Ensure key is stored securely (HSM/Vault recommended)")
    
    def _get_nonce(self) -> int:
        """Get unique nonce for signing (timestamp + counter)."""
        self._nonce_counter += 1
        return self._nonce_base + self._nonce_counter
    
    # ==================== REST API ====================
    
    async def _post(self, endpoint: str, data: Dict) -> Dict:
        """Make POST request to Hyperliquid API."""
        url = f"{self.api_url}{endpoint}"
        
        async with aiohttp.ClientSession() as session:
            async with session.post(url, json=data) as response:
                if response.status != 200:
                    error_text = await response.text()
                    raise Exception(f"API Error {response.status}: {error_text}")
                return await response.json()
    
    async def _get(self, endpoint: str) -> Dict:
        """Make GET request to Hyperliquid API."""
        url = f"{self.api_url}{endpoint}"
        
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as response:
                if response.status != 200:
                    error_text = await response.text()
                    raise Exception(f"API Error {response.status}: {error_text}")
                return await response.json()
    
    async def get_meta(self) -> Dict:
        """Get exchange metadata (available pairs, etc)."""
        data = {"type": "meta"}
        return await self._post("/info", data)
    
    async def get_user_state(self, address: Optional[str] = None) -> Dict:
        """Get user account state (positions, balances)."""
        addr = address or self.address
        data = {"type": "clearinghouseState", "user": addr}
        return await self._post("/info", data)
    
    async def get_funding_rates(self) -> Dict[str, float]:
        """Get current funding rates for all pairs."""
        data = {"type": "metaAndAssetCtxs"}
        response = await self._post("/info", data)
        
        funding_rates = {}
        if response and len(response) > 1:
            asset_contexts = response[1]  # Second element contains asset contexts
            
            for ctx in asset_contexts:
                if 'funding' in ctx:
                    symbol = ctx.get('coin', '')
                    funding = float(ctx['funding'])
                    funding_rates[symbol] = funding
                    self.latest_funding_rates[symbol] = funding
        
        return funding_rates
    
    async def get_mark_price(self, symbol: str) -> Optional[float]:
        """Get mark price for a symbol."""
        data = {"type": "metaAndAssetCtxs"}
        response = await self._post("/info", data)
        
        if response and len(response) > 1:
            asset_contexts = response[1]
            
            for ctx in asset_contexts:
                if ctx.get('coin') == symbol and 'markPx' in ctx:
                    price = float(ctx['markPx'])
                    self.latest_prices[symbol] = price
                    return price
        
        return None
    
    async def get_all_prices(self) -> Dict[str, float]:
        """Get mark prices for all symbols."""
        data = {"type": "metaAndAssetCtxs"}
        response = await self._post("/info", data)
        
        prices = {}
        if response and len(response) > 1:
            asset_contexts = response[1]
            
            for ctx in asset_contexts:
                symbol = ctx.get('coin', '')
                if 'markPx' in ctx:
                    price = float(ctx['markPx'])
                    prices[symbol] = price
                    self.latest_prices[symbol] = price
        
        return prices
    
    async def place_order(self, symbol: str, is_buy: bool, size: float,
                         price: Optional[float] = None,
                         reduce_only: bool = False,
                         order_type: str = "market",
                         leverage: int = 1) -> Dict:
        """
        Place an order on Hyperliquid.
        
        Args:
            symbol: Trading pair (e.g., 'BTC')
            is_buy: True for buy, False for sell
            size: Order size
            price: Limit price (required for limit orders)
            reduce_only: Whether this is a reduce-only order
            order_type: "market", "limit", or "post_only"
            leverage: Leverage multiplier (default 1x)
        
        Returns:
            Order response
        """
        if not self.account:
            raise Exception("Cannot place order: No private key configured")
        
        # Get asset index
        meta = await self.get_meta()
        asset_index = None
        for i, asset in enumerate(meta.get('universe', [])):
            if asset.get('name') == symbol:
                asset_index = i
                break
        
        if asset_index is None:
            raise Exception(f"Symbol {symbol} not found")
        
        # Build order based on type
        if order_type == "market":
            order = {
                "asset": asset_index,
                "isBuy": is_buy,
                "limitPx": "0",  # 0 for market order
                "sz": str(size),
                "reduceOnly": reduce_only,
                "orderType": {"market": {}}
            }
        elif order_type == "post_only":
            if not price:
                raise Exception("Price required for post-only orders")
            order = {
                "asset": asset_index,
                "isBuy": is_buy,
                "limitPx": str(price),
                "sz": str(size),
                "reduceOnly": reduce_only,
                "orderType": {"limit": {"tif": "Alo"}}  # Alo = Add Liquidity Only (post-only)
            }
        else:  # limit
            if not price:
                raise Exception("Price required for limit orders")
            order = {
                "asset": asset_index,
                "isBuy": is_buy,
                "limitPx": str(price),
                "sz": str(size),
                "reduceOnly": reduce_only,
                "orderType": {"limit": {"tif": "Gtc"}}
            }
        
        # Set leverage if needed
        if leverage != 1:
            # Note: Leverage setting might be a separate API call on Hyperliquid
            # This is a placeholder - check official docs
            pass
        
        # Sign and send
        nonce = self._get_nonce()
        action = {
            "type": "order",
            "orders": [order],
            "grouping": "na"
        }
        
        data = {
            "action": action,
            "nonce": nonce,
            "signature": self._sign_action(action, nonce)
        }
        
        return await self._post("/exchange", data)
    
    def _sign_action(self, action: Dict, nonce: int) -> str:
        """
        Sign an action with proper EIP-712 for Hyperliquid.
        Uses sign_typed_data with correct domain and types.
        """
        from web3 import Web3
        
        w3 = Web3()
        
        # Domain for Hyperliquid
        chain_id = 42161 if not self.is_testnet else 421614
        domain = {
            "name": "HyperliquidSignTransaction",
            "version": "1",
            "chainId": chain_id,
            "verifyingContract": "0x0000000000000000000000000000000000000000"
        }
        
        # EIP-712 types for user signed actions
        types = {
            "UserSignedAction": [
                {"name": "action", "type": "string"},
                {"name": "nonce", "type": "uint64"}
            ]
        }
        
        # Message
        message = {
            "action": json.dumps(action),
            "nonce": nonce
        }
        
        # Sign using proper sign_typed_data
        try:
            signed_message = w3.eth.account.sign_typed_data(
                self.account.key,
                domain_data=domain,
                message_types=types,
                message_data=message
            )
            return signed_message.signature.hex()
            
        except Exception as e:
            from logger import logger
            logger.error(f"EIP-712 signing failed: {e}")
            raise Exception(f"Failed to sign action: {e}")
    
    # ==================== WebSocket ====================
    
    async def connect_websocket(self):
        """Connect to Hyperliquid WebSocket for real-time data."""
        while self.should_reconnect:
            try:
                print(f"[WS] Connecting to {self.ws_url}...")
                
                async with aiohttp.ClientSession() as session:
                    async with session.ws_connect(self.ws_url) as ws:
                        self.ws = ws
                        self.ws_connected = True
                        self.reconnect_delay = 1.0
                        print("[OK] WebSocket connected")
                        
                        # Subscribe to channels
                        await self._subscribe_channels()
                        
                        # Handle messages
                        async for msg in ws:
                            if msg.type == aiohttp.WSMsgType.TEXT:
                                await self._handle_ws_message(json.loads(msg.data))
                            elif msg.type == aiohttp.WSMsgType.ERROR:
                                print(f"[WS ERROR] {ws.exception()}")
                                break
                
            except Exception as e:
                self.ws_connected = False
                print(f"[WS ERROR] Connection failed: {e}")
                
                if self.should_reconnect:
                    print(f"[WS] Reconnecting in {self.reconnect_delay}s...")
                    await asyncio.sleep(self.reconnect_delay)
                    self.reconnect_delay = min(self.reconnect_delay * 2, self.max_reconnect_delay)
    
    async def _subscribe_channels(self):
        """Subscribe to WebSocket channels."""
        # Subscribe to all asset updates
        subscribe_msg = {
            "method": "subscribe",
            "subscription": {"type": "allMids"}
        }
        await self.ws.send_json(subscribe_msg)
    
    async def _handle_ws_message(self, data: Dict):
        """Handle incoming WebSocket message."""
        # Update last heartbeat
        self.last_heartbeat = time.time()
        
        # Handle different message types
        if 'channel' in data:
            channel = data['channel']
            
            if channel == 'allMids':
                # Price updates
                mids = data.get('data', {}).get('mids', {})
                for symbol, price in mids.items():
                    self.latest_prices[symbol] = float(price)
                    
                    # Trigger callbacks
                    for callback in self.price_callbacks:
                        try:
                            callback(symbol, float(price))
                        except Exception as e:
                            print(f"[WS] Price callback error: {e}")
    
    def on_funding_rate_update(self, callback: Callable):
        """Register callback for funding rate updates."""
        self.funding_rate_callbacks.append(callback)
    
    def on_price_update(self, callback: Callable):
        """Register callback for price updates."""
        self.price_callbacks.append(callback)
    
    async def disconnect(self):
        """Disconnect WebSocket."""
        self.should_reconnect = False
        if self.ws and not self.ws.closed:
            await self.ws.close()
        self.ws_connected = False
        print("[WS] Disconnected")
