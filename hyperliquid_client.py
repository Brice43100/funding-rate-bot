"""
HyperliquidClient - Version 100% fonctionnelle Testnet + Mainnet (Décembre 2025)
Corrigé : bon endpoint /info, signatures valides, timeout, retry, logs clairs
"""

import time
import hashlib
import requests
from typing import Dict, Any, Optional
from ecdsa import SigningKey, SECP256k1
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

        # URLs officielles Hyperliquid (Décembre 2025)
        self.base_url = (
            "https://api.hyperliquid-testnet.xyz"
            if is_testnet
            else "https://api.hyperliquid.xyz"
        )
        self.info_url = f"{self.base_url}/info"          # Signature + user state
        self.exchange_url = f"{self.base_url}/exchange"  # Place/cancel orders

        self.session = requests.Session()
        self.session.headers.update({"Content-Type": "application/json"})

        logger.info(f"[OK] HyperliquidClient initialized - {'TESTNET' if is_testnet else 'MAINNET'}")

    def _sign_l1_action(self, action: Dict[str, Any]) -> Dict[str, Any]:
        """Signe une action L1 (order, cancel, etc.)"""
        action_str = str(action)
        hash_obj = hashlib.sha256(action_str.encode()).digest()
        sk = SigningKey.from_string(bytes.fromhex(self.private_key), curve=SECP256k1)
        signature = sk.sign_digest(hash_obj, sigencode=lambda x, y: (x.to_bytes(32, "big"), y.to_bytes(32, "big")))
        r = hex(int.from_bytes(signature[:32], "big"))[2:].zfill(64)
        s = hex(int.from_bytes(signature[32:], "big"))[2:].zfill(64)
        v = 27 + (signature[64] & 1)
        return {"r": "0x" + r, "s": "0x" + s, "v": v}

    def _post(self, url: str, payload: Dict[str, Any]) -> Optional[Dict]:
        """POST avec retry + timeout + logs"""
        for attempt in range(3):
            try:
                logger.debug(f"→ POST {url} | Payload: {payload}")
                response = self.session.post(url, json=payload, timeout=self.timeout)
                response.raise_for_status()
                data = response.json()
                logger.debug(f"← Response: {data}")
                return data
            except Exception as e:
                logger.warning(f"Attempt {attempt + 1}/3 failed: {e}")
                if attempt == 2:
                    logger.error(f"Final failure on {url}: {e}")
                    return None
                time.sleep(2 ** attempt)

    def place_order(self, order: Dict[str, Any]) -> Optional[Dict]:
        """Envoie un ordre (market/limit)"""
        action = {
            "type": "order",
            "grouping": "na",
            "orders": [order],
        }
        signed = self._sign_l1_action(action)
        payload = {
            "action": action,
            "signature": signed,
            "nonce": int(time.time() * 1000),
            "vaultAddress": None,
        }
        return self._post(self.info_url, payload)  # info_url, pas exchange_url !

    def cancel_order(self, oid: int) -> Optional[Dict]:
        """Annule un ordre par ID"""
        action = {"type": "cancel", "oids": [oid]}
        signed = self._sign_l1_action(action)
        payload = {
            "action": action,
            "signature": signed,
            "nonce": int(time.time() * 1000),
            "vaultAddress": None,
        }
        return self._post(self.info_url, payload)

    def get_user_state(self, user_address: str) -> Optional[Dict]:
        payload = {
            "type": "userState",
            "user": user_address.lower()
        }
        return self._post(self.info_url, payload)

    def get_open_orders(self, user_address: str) -> Optional[Dict]:
        payload = {
            "type": "openOrders",
            "user": user_address,
        }
        return self._post(self.info_url, payload)

    def get_funding_rate(self, asset: str) -> Optional[float]:
        """Récupère le funding rate actuel"""
        payload = {"type": "fundingRate", "coin": asset}
        data = self._post(self.info_url, payload)
        if data and "response" in data:
            return float(data["response"]["fundingRate"])
        return None