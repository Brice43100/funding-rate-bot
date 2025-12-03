"""
Arbitrage Engine - Core trading logic for funding rate arbitrage.
Fully async-compatible with sync DB calls offloaded to thread pool (Option A).
"""

import asyncio
import time
from datetime import datetime
from typing import Dict, List, Optional

from hyperliquid_client import HyperliquidClient
from position_manager import PositionManager
from risk_manager import RiskManager
from database import Database
from config import config
from logger import logger


class ArbitrageEngine:
    """Main engine for funding rate arbitrage strategy."""

    def __init__(
        self,
        client: HyperliquidClient,
        position_manager: PositionManager,
        risk_manager: RiskManager,
        database: Database,
    ):
        self.client = client
        self.position_manager = position_manager
        self.risk_manager = risk_manager
        self.db = database

        self.trading_pairs = config.TRADING_PAIRS
        self.min_funding_rate = config.MIN_FUNDING_RATE

        self.running = False
        self.opportunities_found = 0
        self.trades_executed = 0

        self._error_count = 0
        self._max_errors = 5

        # Telegram notifier
        from telegram_notifier import TelegramNotifier
        self.telegram = TelegramNotifier(
            bot_token=config.TELEGRAM_BOT_TOKEN,
            chat_id=config.TELEGRAM_CHAT_ID,
            enabled=config.TELEGRAM_ENABLED,
        )

        # Thread pool executor pour les appels DB sync
        self._executor = asyncio.get_event_loop()._default_executor  # Utilise le pool par défaut

        logger.info("[OK] Arbitrage Engine initialized (async-ready with run_in_executor)")

    async def start(self):
        """Start the arbitrage engine."""
        self.running = True
        logger.info("=" * 60)
        logger.info("[START] ARBITRAGE ENGINE STARTED")
        logger.info("=" * 60)

        await self.client.connect_websocket()

        # Lancement des tâches parallèles
        await asyncio.gather(
            self._monitoring_loop(),
            self._auto_close_loop(),
            self._metrics_loop(),
            return_exceptions=True,
        )

    async def stop(self):
        """Stop the engine gracefully."""
        self.running = False
        logger.info("[STOP] Arbitrage engine stopping...")

    # ===================================================================
    # BOUCLE PRINCIPALE DE MONITORING (non-bloquante grâce à run_in_executor)
    # ===================================================================
    async def _monitoring_loop(self):
        loop = asyncio.get_running_loop()

        while self.running:
            try:
                for pair in self.trading_pairs:
                    if not self.running:
                        break

                    # Récupération des données (async)
                    funding_rate = await self.client.get_funding_rate(pair)
                    current_price = await self.client.get_current_price(pair)

                    if funding_rate is None or current_price is None:
                        continue

                    # INSERT DB → OFFLOADÉ DANS UN THREAD (non-bloquant)
                    await loop.run_in_executor(
                        self._executor,
                        self.db.insert_funding_rate,
                        pair,
                        funding_rate,
                        current_price,
                    )

                    # Vérification d’opportunité (async)
                    await self._check_opportunity(pair, funding_rate, current_price)

                await asyncio.sleep(config.MONITOR_INTERVAL or 5)

            except Exception as e:
                self._error_count += 1
                logger.error(f"[MONITOR] Error: %s (error %d/%d)", e, self._error_count, self._max_errors)
                if self._error_count >= self._max_errors:
                    logger.critical("[CRITICAL] Too many errors → Emergency stop")
                    await self.emergency_close_all("Too many monitoring errors")
                    return
                await asyncio.sleep(5)

    # ===================================================================
    # AUTRES MÉTHODES CRITIQUES (toutes rendues non-bloquantes)
    # ===================================================================
    async def _update_metrics(self):
        """Update performance metrics in database (offloaded)."""
        loop = asyncio.get_running_loop()
        summary = self.position_manager.get_portfolio_summary()

        recent_trades = await loop.run_in_executor(self._executor, self.db.get_recent_trades, 100)
        # ... calcul win_rate, trades_today, etc. (inchangé) ...

        metrics = {
            "total_capital": summary["total_capital"],
            "available_capital": summary["available_capital"],
            "total_pnl": summary["total_pnl"],
            "realized_pnl": summary["realized_pnl"],
            "unrealized_pnl": summary["unrealized_pnl"],
            "num_open_positions": summary["num_positions"],
            "num_trades_today": 0,  # rempli après calcul
            "win_rate": 0.0,
        }

        await loop.run_in_executor(
            self._executor,
            self.db.save_performance_metric,
            metrics,
        )

    async def _metrics_loop(self):
        """Boucle périodique d’update des métriques."""
        while self.running:
            await self._update_metrics()
            await asyncio.sleep(60)  # toutes les minutes

    async def _close_position(self, pair: str, reason: str = "manual"):
        """Close position with DB update offloaded."""
        loop = asyncio.get_running_loop()
        position = self.position_manager.get_position(pair)
        if not position:
            return

        # ... logique de clôture existante ...

        # Sauvegarde du trade fermé → non-bloquant
        trade_data = {  # à adapter selon votre schema
            "pair": pair,
            "side": position.side,
            "entry_price": position.entry_price,
            "exit_price": exit_price,
            "size": position.size,
            "pnl": pnl,
            "status": "CLOSED",
            "timestamp": datetime.utcnow().isoformat(),
        }

        await loop.run_in_executor(self._executor, self.db.insert_trade, trade_data)

        # Notification Telegram (async)
        if config.NOTIFY_ON_CLOSE:
            await self.telegram.send_position_closed(...)

    # ===================================================================
    # Méthodes utilitaires inchangées (get_current_price, _check_opportunity, etc.)
    # ===================================================================
    async def get_current_price(self, symbol: str) -> Optional[float]:
        return self.client.latest_prices.get(symbol)

    async def _check_opportunity(self, pair: str, funding_rate: float, price: float):
        # Votre logique d’opportunité existante
        if funding_rate > self.min_funding_rate:
            self.opportunities_found += 1
            if self.risk_manager.can_open_position(pair, funding_rate):
                await self._execute_trade(pair, "SHORT", price, funding_rate=funding_rate)

    async def emergency_close_all(self, reason: str):
        """Ferme toutes les positions en urgence."""
        logger.critical(f"[EMERGENCY] Closing all positions: {reason}")
        for pos in list(self.position_manager.positions.values()):
            await self._close_position(pos.pair, reason=f"emergency_{reason}")
        self.running = False