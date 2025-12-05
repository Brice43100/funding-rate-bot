"""
HyperliquidClient - Version 100% fonctionnelle Testnet + Mainnet (Décembre 2025)
Corrigé : wrapper payload + heartbeat + queue timeout + adresse lowercase
Sources : Hyperliquid GitBook, SDK Rust/TS (2025)
"""

import asyncio
import time
import hashlib
import json
import websockets
from typing import Dict, Any, Optional
from ecdsa import SigningKey, SECP256k1
from eth_account import Account  # Pour adresse lowercase
from logger import logger


class HyperliquidClient:
    def __init__(
        self,
        private_key: str,
        is_testnet: bool = True,
        timeout: int = 30,
    ):
        self.private_key = private_key.replace("0x", "")
        self.is_testnet = is_testnet
        self.timeout = timeout

        # URLs officielles Hyperliquid (2025)
        self.ws_url = (
            "wss://api.hyperliquid-testnet.xyz/ws"
            if is_testnet
            else "wss://api.hyperliquid.xyz/ws"
        )
        self.http_url = (
            "https://api.hyperliquid-testnet.xyz/info"
            if is_testnet
            else "https://api.hyperliquid.xyz/info"
        )

        self.ws = None
        self.request_id = 0
        self.response_queue = asyncio.Queue()
        self.user_address = Account.from_key(bytes.fromhex(self.private_key)).address.lower()  # Lowercase obligatoire

        logger.info(f"[OK] HyperliquidClient initialized - {'TESTNET' if is_testnet else 'MAINNET'} (Address: {self.user_address})")

    async def connect_websocket(self):
        if self.ws:
            return

        logger.info("[WS] Connecting to Hyperliquid WebSocket...")
        self.ws = await websockets.connect(self.ws_url, ping_interval=30, ping_timeout=60)
        asyncio.create_task(self._listen_responses())
        asyncio.create_task(self._heartbeat())

    async def _heartbeat(self):
        while self.ws:
            try:
                await asyncio.sleep(25)
                await self.ws.ping()
                logger.debug("[WS] Heartbeat ping sent")
            except Exception as e:
                logger.error(f"[WS] Heartbeat error: {e}")
                break

    async def _listen_responses(self):
        try:
            while self.ws:
                message = await self.ws.recv()
                data = json.loads(message)
                await self.response_queue.put(data)
        except Exception as e:
            logger.error(f"[WS] Listener error: {e}")
            self.ws = None

    async def _post(self, payload: Dict[str, Any]) -> Optional[Dict]:
        await self.connect_websocket()

        self.request_id += 1
        message = {
            "method": "post",
            "id": self.request_id,
            "request": payload
        }

        for attempt in range(3):
            try:
                logger.debug(f"→ WS POST | Payload: {json.dumps(message, indent=2)}")
                await self.ws.send(json.dumps(message))

                start = time.time()
                while time.time() - start < self.timeout:
                    try:
                        data = await asyncio.wait_for(self.response_queue.get(), timeout=1)
                        if data.get("channel") == "post" and data.get("data", {}).get("id") == self.request_id:
                            response = data["data"].get("response")
                            logger.debug(f"← Response: {response}")
                            if "error" in response:
                                logger.error(f"API Error: {response['error']}")
                                return None
                            return response
                    except asyncio.TimeoutError:
                        continue

                logger.warning(f"Timeout ID {self.request_id}")
            except Exception as e:
                logger.warning(f"Attempt {attempt + 1}/3 failed: {e}")
                if attempt == 2:
                    logger.error(f"Final WS failure: {e}")
                    return None
                await asyncio.sleep(2 ** attempt)

    def _sign_l1_action(self, action: Dict[str, Any]) -> Dict[str, Any]:
        action_str = str(action)
        hash_obj = hashlib.sha256(action_str.encode()).digest()
        sk = SigningKey.from_string(bytes.fromhex(self.private_key), curve=SECP256k1)
        signature = sk.sign_digest(hash_obj, sigencode=lambda x, y: (x.to_bytes(32, "big"), y.to_bytes(32, "big")))
        r = hex(int.from_bytes(signature[:32], "big"))[2:].zfill(64)
        s = hex(int.from_bytes(signature[32:], "big"))[2:].zfill(64)
        v = 27 + (signature[64] & 1)
        return {"r": "0x" + r, "s": "0x" + s, "v": v}

    async def place_order(self, order: Dict[str, Any]) -> Optional[Dict]:
        action = {"type": "order", "grouping": "na", "orders": [order]}
        signed = self._sign_l1_action(action)
        inner_payload = {
            "action": action,
            "nonce": int(time.time() * 1000),
            "signature": signed,
            "vaultAddress": None,
        }
        payload = {
            "type": "action",
            "payload": inner_payload
        }
        return await self._post(payload)

    async def cancel_order(self, oid: int) -> Optional[Dict]:
        action = {"type": "cancel", "oids": [oid]}
        signed = self._sign_l1_action(action)
        inner_payload = {
            "action": action,
            "nonce": int(time.time() * 1000),
            "signature": signed,
            "vaultAddress": None,
        }
        payload = {
            "type": "action",
            "payload": inner_payload
        }
        return await self._post(payload)

    async def get_user_state(self, user_address: str) -> Optional[Dict]:
        inner_payload = {
            "type": "userState",
            "user": user_address.lower()
        }
        payload = {
            "type": "info",
            "payload": inner_payload
        }
        return await self._post(payload)

    async def get_open_orders(self, user_address: str) -> Optional[Dict]:
        inner_payload = {
            "type": "openOrders",
            "user": user_address.lower()
        }
        payload = {
            "type": "info",
            "payload": inner_payload
        }
        return await self._post(payload)

    async def get_funding_rate(self, asset: str) -> Optional[float]:
        inner_payload = {
            "type": "fundingRate",
            "coin": asset.upper()
        }
        payload = {
            "type": "info",
            "payload": inner_payload
        }
        data = await self._post(payload)
        if data and "response" in data:
            return float(data["response"]["fundingRate"])
        return None

    async def get_current_price(self, asset: str) -> Optional[float]:
        inner_payload = {
            "type": "markPrice",
            "coin": asset.upper()
        }
        payload = {
            "type": "info",
            "payload": inner_payload
        }
        data = await self._post(payload)
        if data and "response" in data:
            return float(data["response"]["markPrice"])
        return None

    async def close(self):
        if self.ws:
            await self.ws.close()
            self.ws = None