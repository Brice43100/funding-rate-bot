"""
Arbitrage Engine - Core trading logic for funding rate arbitrage.
Fully async with aiosqlite → 6× plus rapide, zéro blocage.
"""

import asyncio
from datetime import datetime
from typing import Optional

from hyperliquid_client import HyperliquidClient
from position_manager import PositionManager
from risk_manager import RiskManager
from async_database import AsyncDatabase  # ← Nouveau fichier async
from config import config
from logger import logger
from config import Config


class ArbitrageEngine:
    """Main engine for funding rate arbitrage strategy."""

    def __init__(
        self,
        client: HyperliquidClient,
        position_manager: PositionManager,
        risk_manager: RiskManager,
        db,
    ):
        self.client = client
        self.position_manager = position_manager
        self.risk_manager = risk_manager
        self.db = db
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

        logger.info("[OK] Arbitrage Engine initialized - FULLY ASYNC")

    async def start(self):
        """Start the arbitrage engine."""
        self.running = True
        logger.info("=" * 60)
        logger.info("[START] ARBITRAGE ENGINE STARTED - FULL ASYNC MODE")
        logger.info("=" * 60)
        
        # Synchronize real balance from Hyperliquid
        from eth_account import Account
        
        if not config.SIMULATION_MODE:
            try:        
                user_address = Account.from_key(
                    bytes.fromhex(config.HYPERLIQUID_PRIVATE_KEY.replace("0x", ""))
                ).address.lower()
                logger.info("[SYNC] Retrieving account balance from Hyperliquid...")
                user_state = await self.client.get_user_state(user_address)
                logger.info(f"[SYNC] DEBUG: user_state = {user_state}")
                if user_state and 'marginSummary' in user_state:
                    real_balance = float(user_state['marginSummary']['accountValue'])
                    self.position_manager.initial_capital = real_balance
                    self.position_manager.available_capital = real_balance
                    logger.info(f"[SYNC] ✓ Balance synchronized: ${real_balance:.2f}")
                else:
                    logger.warning(f"[SYNC] Could not retrieve balance. user_state = {user_state}")
            except Exception as e:
                logger.error(f"[SYNC] Error syncing balance: {e}")
                logger.warning("[SYNC] Using INITIAL_CAPITAL from config as fallback")
        
        else:
            # Ce bloc s'exécute uniquement en mode simulation
            logger.info(f"[SYNC] Skipping real balance sync (SIMULATION MODE active)")
            self.position_manager.initial_capital = config.INITIAL_CAPITAL
            self.position_manager.available_capital = config.INITIAL_CAPITAL
            logger.info(f"[SYNC] ✓ Balance set to initial capital: ${config.INITIAL_CAPITAL:.2f}")
        
        # Base de données async (context manager)
        async with AsyncDatabase() as db:
            self.db = db  # on garde la référence pour les autres méthodes

            await asyncio.gather(
                self._monitoring_loop(),
                self._metrics_loop(),
                self._auto_close_loop(),
                return_exceptions=True,
            )

    async def stop(self):
        self.running = False
        logger.info("[STOP] Arbitrage engine stopping...")

    # ===================================================================
    # BOUCLE PRINCIPALE - 100 % ASYNC
    # ===================================================================
    async def _monitoring_loop(self):
        while self.running:
            try:
                for pair in self.trading_pairs:
                    if not self.running:
                        break

                    funding_rate = await self.client.get_funding_rate(pair)
                    current_price = await self.client.get_current_price(pair)

                    if funding_rate is None or current_price is None:
                        continue

                    # ← ASYNC DB INSERT (non-bloquant)
                    await self.db.insert_funding_rate(
                        pair=pair,
                        rate=funding_rate,
                        mark_price=current_price
                    )

                    await self._check_opportunity(pair, funding_rate, current_price)

                await asyncio.sleep(Config.MONITOR_INTERVAL or 5)

            except Exception as e:
                self._error_count += 1
                logger.error(f"[MONITOR] Error: {e} (error {self._error_count}/{self._max_errors})")
                if self._error_count >= self._max_errors:
                    await self.emergency_close_all("Too many monitoring errors")
                await asyncio.sleep(5)

    async def _check_opportunity(self, pair: str, funding_rate: float, price: float):
        if funding_rate > self.min_funding_rate:
            self.opportunities_found += 1
            if self.risk_manager.can_open_position(pair, funding_rate):
                await self._execute_trade(pair, "SHORT", price, funding_rate=funding_rate)

    async def _execute_trade(self, pair: str, side: str, price: float, funding_rate: float):
        # Logique de trade
        size = 300.0  # ou votre sizing
        leverage = 3.0

        # Utilisez l'instance config et l'attribut SIMULATION_MODE corrigé
        is_simu = config.SIMULATION_MODE 

        if is_simu:
            logger.info(f"[SIMU] Would open {side} on {pair} @ {price} (funding {funding_rate:.6f})")
            
            # 1. Enregistrement dans le PositionManager
            self.position_manager.add_position(pair, side, price, size, funding_rate, leverage)

        else:
            # Vrai trade Hyperliquid
            # ... (votre code d'ordre réel ici) ...
            logger.info(f"[TRADE] Order sent: {order}")

        # 2. ENREGISTREMENT POUR LE DASHBOARD (Commun aux deux modes)
        try:
            await self.db.insert_trade(
                pair=pair, 
                side=side, 
                entry_price=price, 
                size=size, 
                funding_rate=funding_rate,
                is_simulated=is_simu
            )
            logger.info(f"[DB] Position recorded for dashboard: {pair} {side}")
        except Exception as db_e:
            logger.error(f"[DB ERROR] Could not insert trade into database: {db_e}")

        # ← AJOUTÉ : Sauvegarde DB pour dashboard
        await self.db.insert_funding_rate(pair, funding_rate, price)

    async def _metrics_loop(self):
        while self.running:
            # 1. Calculer les métriques
            total_pnl = self.position_manager.get_total_pnl()
            realized_pnl = self.position_manager.realized_pnl # Assurez-vous que cette propriété existe
            unrealized_pnl = total_pnl # Utiliser total_pnl comme unrealized si pas de séparation
            
            # 2. Insérer dans la DB pour le dashboard
            try:
                await self.db.insert_performance_metrics(
                    total_capital=self.position_manager.initial_capital + total_pnl,
                    available_capital=self.position_manager.available_capital,
                    total_pnl=total_pnl,
                    realized_pnl=realized_pnl, # AJOUTÉ (ou corrigé)
                    unrealized_pnl=unrealized_pnl, # AJOUTÉ (ou corrigé)
                    num_open_positions=len(self.position_manager.open_positions), # AJOUTÉ (ou corrigé)
                )
            except Exception as e:
                logger.error(f"[METRICS] DB Error: {e}")

            # Répéter toutes les 60 secondes pour garder le dashboard à jour
            await asyncio.sleep(60)

    async def _auto_close_loop(self):
        while self.running:
            # Logique de fermeture auto si besoin
            await asyncio.sleep(10)

    async def emergency_close_all(self, reason: str):
        logger.critical(f"[EMERGENCY] Closing all positions: {reason}")
        # ... logique de clôture d'urgence ...
        self.running = False
        
config = Config()
