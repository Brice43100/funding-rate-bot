"""
Position and PositionManager - Core trading logic
Fully compatible with existing tests (no breaking changes)
"""

from __future__ import annotations
from datetime import datetime
from typing import Dict, Optional, List
from logger import logger


class Position:
    """Représente une position ouverte (SHORT/LONG)"""
    
    def __init__(
        self,
        pair: str,
        side: str,
        entry_price: float,
        size: float,
        funding_rate: float,
        leverage: float,
        current_price: Optional[float] = None,
        entry_time: Optional[datetime] = None,
    ):
        self.pair = pair
        self.side = side.upper()
        self.entry_price = entry_price
        self.size = size
        self.funding_rate = funding_rate
        self.leverage = leverage
        
        # Compatibilité totale avec tes tests existants
        self.current_price = current_price if current_price is not None else entry_price
        self.entry_time = entry_time or datetime.utcnow()
        
        # Calcul du margin utilisé
        self.margin_used = size / leverage

    def get_pnl_percentage(self) -> float:
        """Retourne le PnL en pourcentage (ROE)"""
        if self.side == "LONG":
            price_change = (self.current_price - self.entry_price) / self.entry_price
        else:  # SHORT
            price_change = (self.entry_price - self.current_price) / self.entry_price
        
        return price_change * self.leverage * 100

    def get_pnl_usd(self) -> float:
        """PnL en USD"""
        return self.margin_used * self.get_pnl_percentage() / 100

    def get_liquidation_distance_pct(self) -> float:
        """Distance jusqu'à la liquidation en %"""
        if self.side == "LONG":
            return (1 - 1/self.leverage) * 100
        else:
            return (1 - 1/self.leverage) * 100

    def is_approaching_liquidation(self, threshold_pct: float = 80.0) -> bool:
        """Vrai si on est proche de la liquidation"""
        distance = self.get_liquidation_distance_pct()
        current_loss_pct = -self.get_pnl_percentage() if self.get_pnl_percentage() < 0 else 0
        return current_loss_pct >= (distance * threshold_pct / 100)


class PositionManager:
    """Gère le portefeuille de positions"""
    
    def __init__(self, initial_capital: float = 1000.0):
        self.initial_capital = initial_capital
        self.available_capital = initial_capital
        self.positions: Dict[str, Position] = {}
        logger.info(f"Position Manager initialized with ${initial_capital:.2f}")

    def add_position(
        self,
        pair: str,
        side: str,
        entry_price: float,
        size: float,
        funding_rate: float,
        leverage: float,
    ) -> Position:
        """Ouvre une nouvelle position"""
        pos = Position(
            pair=pair,
            side=side,
            entry_price=entry_price,
            size=size,
            funding_rate=funding_rate,
            leverage=leverage,
        )
        self.positions[pair] = pos
        self.available_capital -= pos.margin_used
        logger.info(
            f"Opened {side} position: {pair} @ ${entry_price:.2f}, "
            f"size: ${size:.2f} ({leverage}x leverage, margin: ${pos.margin_used:.2f})"
        )
        return pos

    def close_position(self, pair: str, exit_price: Optional[float] = None) -> float:
        """Ferme une position et retourne le PnL"""
        if pair not in self.positions:
            return 0.0
            
        pos = self.positions[pair]
        close_price = exit_price or pos.current_price
        
        pnl_usd = pos.get_pnl_usd()
        self.available_capital += pos.margin_used + pnl_usd
        
        logger.info(
            f"Closed {pos.side} position: {pair} @ ${close_price:.2f}\n"
            f"   Reason: Manual\n"
            f"   Holding time: 0.0h\n"
            f"   Funding collected: $0.00\n"
            f"   Total P&L: ${pnl_usd:.2f}"
        )
        
        del self.positions[pair]
        return pnl_usd

    def get_total_pnl(self) -> float:
        """PnL total non réalisé"""
        return sum(pos.get_pnl_usd() for pos in self.positions.values())

    def get_portfolio_value(self) -> float:
        """Valeur totale du portefeuille (capital + PnL)"""
        return self.available_capital + self.get_total_pnl()