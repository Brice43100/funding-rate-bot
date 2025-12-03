"""
Position Manager for tracking and managing trading positions.
Handles position sizing, P&L calculations, and exposure tracking.
Includes safe division protections to prevent crashes.
"""

from typing import Dict, List, Optional
from datetime import datetime
from dataclasses import dataclass
from logger import logger
from safety_utils import safe_divide, safe_percentage

@dataclass
class Position:
    """Represents a trading position."""
    pair: str
    side: str  # 'LONG' or 'SHORT'
    entry_price: float
    current_price: float
    size: float
    funding_rate: float
    entry_time: datetime
    unrealized_pnl: float = 0.0
    funding_collected: float = 0.0
    leverage: int = 1
    margin_used: float = 0.0
    
    def get_liquidation_price(self) -> float:
        """Calculate liquidation price based on leverage and side."""
        if self.leverage == 1:
            return 0.0 if self.side == 'LONG' else float('inf')
        
        if self.side == 'LONG':
            return self.entry_price * (1 - 1/self.leverage)
        else:  # SHORT
            return self.entry_price * (1 + 1/self.leverage)
    
    def get_liquidation_distance_pct(self) -> float:
        """Get distance to liquidation as percentage (safe division)."""
        if self.leverage == 1:
            return 100.0
        
        liq_price = self.get_liquidation_price()
        
        if self.side == 'LONG':
            distance = safe_percentage(self.current_price - liq_price, self.current_price, default=100.0)
        else:  # SHORT
            distance = safe_percentage(liq_price - self.current_price, self.current_price, default=100.0)
        
        return max(0.0, distance)
    
    def is_approaching_liquidation(self, buffer_pct: float = 0.2) -> bool:
        """Check if position is approaching liquidation within buffer."""
        if self.leverage == 1:
            return False
        
        distance = self.get_liquidation_distance_pct()
        return distance <= (buffer_pct * 100)
    
    def get_holding_time(self) -> float:
        """Get how long the position has been held in seconds."""
        return (datetime.now() - self.entry_time).total_seconds()
    
    def should_close_funding_too_low(self, min_rate: float) -> bool:
        """Check if funding rate dropped below minimum threshold."""
        return abs(self.funding_rate) < min_rate
    
    def should_close_negative_funding(self) -> bool:
        """Check if funding rate became negative (for LONG positions)."""
        if self.side == 'LONG':
            return self.funding_rate < 0
        else:  # SHORT positions benefit from negative funding
            return self.funding_rate > 0
    
    def should_close_time_limit(self, max_time: int) -> bool:
        """Check if position held longer than max time."""
        return self.get_holding_time() > max_time
    
    def should_close_profit_target(self, target_pct: float) -> bool:
        """Check if profit target reached."""
        profit_pct = safe_divide(self.funding_collected, self.size, default=0.0)
        return profit_pct >= target_pct
    
    def update_pnl(self, current_price: float, fee_rate: float = 0.0005):
        """
        Update unrealized P&L based on current price.
        
        Args:
            current_price: Current market price
            fee_rate: Trading fee rate (default 0.05%)
        """
        self.current_price = current_price
        
        # Safe division for quantity calculation
        quantity = safe_divide(self.size, self.entry_price, default=0.0)
        
        # Calculate raw P&L
        if self.side == 'LONG':
            raw_pnl = (current_price - self.entry_price) * quantity
        else:  # SHORT
            raw_pnl = (self.entry_price - current_price) * quantity
        
        # Subtract fees
        entry_fee = self.size * fee_rate
        exit_fee = (quantity * current_price) * fee_rate
        total_fees = entry_fee + exit_fee
        
        self.unrealized_pnl = raw_pnl - total_fees
    
    def get_value(self) -> float:
        """Get current position value (safe division)."""
        quantity = safe_divide(self.size, self.entry_price, default=0.0)
        return quantity * self.current_price
    
    def get_unrealized_pnl(self) -> float:
        """Get unrealized P&L."""
        return self.unrealized_pnl
    
    def get_pnl_percentage(self) -> float:
        """Get P&L as percentage of margin used (ROE) with safe division."""
        basis = self.margin_used if self.margin_used > 0 else self.size
        return safe_percentage(self.unrealized_pnl, basis, default=0.0)
    
    def to_dict(self) -> dict:
        """Convert position to dictionary for API serialization."""
        return {
            'pair': self.pair,
            'side': self.side,
            'entry_price': self.entry_price,
            'current_price': self.current_price,
            'size': self.size,
            'margin_used': self.margin_used,
            'leverage': self.leverage,
            'unrealized_pnl': self.unrealized_pnl,
            'pnl_percentage': self.get_pnl_percentage(),
            'funding_rate': self.funding_rate,
            'liquidation_price': self.get_liquidation_price(),
            'liquidation_distance_pct': self.get_liquidation_distance_pct(),
            'entry_time': self.entry_time.isoformat() if isinstance(self.entry_time, datetime) else str(self.entry_time)
        }


class PositionManager:
    """Manages all trading positions."""
    
    def __init__(self, initial_capital: float):
        """
        Initialize position manager.
        
        Args:
            initial_capital: Starting capital in USD
        """
        self.initial_capital = initial_capital
        self.positions: Dict[str, Position] = {}
        self.realized_pnl = 0.0
        
        logger.info(f"Position Manager initialized with ${initial_capital:,.2f}")
    
    def add_position(self, pair: str, side: str, entry_price: float,
                    size: float, funding_rate: float, leverage: int = 1) -> Position:
        """
        Add a new position.
        
        Args:
            pair: Trading pair
            side: 'LONG' or 'SHORT'
            entry_price: Entry price
            size: Position size in USD
            funding_rate: Current funding rate
            leverage: Leverage multiplier
            
        Returns:
            Created position
        """
        margin_used = safe_divide(size, leverage, default=size)
        
        position = Position(
            pair=pair,
            side=side,
            entry_price=entry_price,
            current_price=entry_price,
            size=size,
            funding_rate=funding_rate,
            entry_time=datetime.now(),
            leverage=leverage,
            margin_used=margin_used
        )
        
        self.positions[pair] = position
        
        if leverage > 1:
            logger.info(f"Opened {side} position: {pair} @ ${entry_price:,.2f}, size: ${size:,.2f} ({leverage}x leverage, margin: ${margin_used:,.2f})")
        else:
            logger.info(f"Opened {side} position: {pair} @ ${entry_price:,.2f}, size: ${size:,.2f}")
        
        return position
    
    def close_position(self, pair: str, exit_price: float, reason: str = "Manual") -> Optional[float]:
        """
        Close a position and calculate realized P&L.
        
        Args:
            pair: Trading pair
            exit_price: Exit price
            reason: Reason for closing
            
        Returns:
            Realized P&L
        """
        if pair not in self.positions:
            logger.warning(f"No position found for {pair}")
            return None
        
        position = self.positions[pair]
        position.update_pnl(exit_price)
        
        pnl = position.unrealized_pnl + position.funding_collected
        self.realized_pnl += pnl
        
        holding_time_hours = safe_divide(position.get_holding_time(), 3600, default=0.0)
        logger.info(f"Closed {position.side} position: {pair} @ ${exit_price:,.2f}")
        logger.info(f"  Reason: {reason}")
        logger.info(f"  Holding time: {holding_time_hours:.1f}h")
        logger.info(f"  Funding collected: ${position.funding_collected:,.2f}")
        logger.info(f"  Total P&L: ${pnl:,.2f}")
        
        del self.positions[pair]
        return pnl
    
    def update_position_price(self, pair: str, current_price: float):
        """Update position with current market price."""
        if pair in self.positions:
            self.positions[pair].update_pnl(current_price)
    
    def get_position(self, pair: str) -> Optional[Position]:
        """Get a specific position."""
        return self.positions.get(pair)
    
    def has_position(self, pair: str) -> bool:
        """Check if a position exists for a pair."""
        return pair in self.positions
    
    def get_all_positions(self) -> List[Position]:
        """Get all open positions."""
        return list(self.positions.values())
    
    def get_total_unrealized_pnl(self) -> float:
        """Calculate total unrealized P&L across all positions."""
        return sum(pos.unrealized_pnl for pos in self.positions.values())
    
    def get_total_pnl(self) -> float:
        """Get total P&L (realized + unrealized)."""
        return self.realized_pnl + self.get_total_unrealized_pnl()
    
    def get_total_exposure(self) -> float:
        """Get total position exposure in USD."""
        return sum(pos.margin_used for pos in self.positions.values())
    
    def get_available_capital(self) -> float:
        """Calculate available capital for new positions."""
        total_capital = self.initial_capital + self.get_total_pnl()
        used_capital = self.get_total_exposure()
        return total_capital - used_capital
    
    def get_total_capital(self) -> float:
        """Get total capital (initial + P&L)."""
        return self.initial_capital + self.get_total_pnl()
    
    def get_portfolio_summary(self) -> Dict:
        """Get comprehensive portfolio summary."""
        total_capital = self.get_total_capital()
        unrealized_pnl = self.get_total_unrealized_pnl()
        
        return {
            'initial_capital': self.initial_capital,
            'total_capital': total_capital,
            'available_capital': self.get_available_capital(),
            'total_exposure': self.get_total_exposure(),
            'realized_pnl': self.realized_pnl,
            'unrealized_pnl': unrealized_pnl,
            'total_pnl': self.get_total_pnl(),
            'total_pnl_pct': safe_percentage(self.get_total_pnl(), self.initial_capital, default=0.0),
            'num_positions': len(self.positions),
            'positions': [
                {
                    'pair': pos.pair,
                    'side': pos.side,
                    'entry_price': pos.entry_price,
                    'current_price': pos.current_price,
                    'size': pos.size,
                    'funding_rate': pos.funding_rate,
                    'unrealized_pnl': pos.unrealized_pnl,
                    'pnl_pct': pos.get_pnl_percentage(),
                    'entry_time': pos.entry_time.isoformat()
                }
                for pos in self.positions.values()
            ]
        }
    
    def get_status(self) -> Dict:
        """Get current status summary."""
        total_capital = self.get_total_capital()
        total_exposure = self.get_total_exposure()
        
        return {
            'total_capital': total_capital,
            'available_capital': self.get_available_capital(),
            'total_exposure': total_exposure,
            'exposure_pct': safe_divide(total_exposure, total_capital, default=0.0),
            'total_pnl': self.get_total_pnl(),
            'realized_pnl': self.realized_pnl,
            'unrealized_pnl': self.get_total_unrealized_pnl(),
            'num_positions': len(self.positions),
            'funding_collected': sum(pos.funding_collected for pos in self.positions.values())
        }
    
    def display_summary(self):
        """Display portfolio summary to console."""
        status = self.get_status()
        
        print("\n" + "="*60)
        print("[STATS] PORTFOLIO SUMMARY")
        print("="*60)
        print(f"Total Capital:      ${status['total_capital']:,.2f}")
        print(f"Available Capital:  ${status['available_capital']:,.2f}")
        print(f"Total Exposure:     ${status['total_exposure']:,.2f} ({status['exposure_pct']*100:.1f}%)")
        print(f"Realized P&L:       ${status['realized_pnl']:,.2f}")
        print(f"Unrealized P&L:     ${status['unrealized_pnl']:,.2f}")
        print(f"Total P&L:          ${status['total_pnl']:,.2f}")
        print(f"Open Positions:     {status['num_positions']}")
        
        if self.positions:
            print("\n" + "-"*60)
            print("OPEN POSITIONS:")
            for pos in self.positions.values():
                print(f"\n  {pos.pair} ({pos.side})")
                print(f"    Entry:  ${pos.entry_price:,.2f}")
                print(f"    Current: ${pos.current_price:,.2f}")
                print(f"    Size:    ${pos.size:,.2f} ({pos.leverage}x leverage)")
                print(f"    P&L:     ${pos.unrealized_pnl:,.2f} ({pos.get_pnl_percentage():.2f}%)")
                print(f"    Funding: {pos.funding_rate*100:.4f}%")
                print(f"    Liq Distance: {pos.get_liquidation_distance_pct():.1f}%")
        
        print("="*60 + "\n")
