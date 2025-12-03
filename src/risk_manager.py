"""
Risk Manager for validating trades and enforcing risk limits.
Implements pre-trade checks, position limits, stop-loss, and trailing stops.
"""

from typing import Optional, Tuple, Dict
from position_manager import PositionManager
from logger import logger

class RiskManager:
    """Manages trading risk and enforces limits."""
    
    def __init__(self, position_manager: PositionManager, 
                 max_position_size: float, stop_loss_threshold: float,
                 trailing_stop_pct: float = 0.05):
        """
        Initialize risk manager.
        
        Args:
            position_manager: Position manager instance
            max_position_size: Maximum position size in USD
            stop_loss_threshold: Stop-loss threshold in USD (loss amount)
            trailing_stop_pct: Trailing stop percentage (default 5%)
        """
        self.position_manager = position_manager
        self.max_position_size = max_position_size
        self.stop_loss_threshold = stop_loss_threshold
        self.trailing_stop_pct = trailing_stop_pct
        self.trailing_stop_pct = trailing_stop_pct
        self.emergency_stop = False
        self.max_exposure_pct = 0.50  # Default 50% max exposure per asset
        
        # Track high water marks for trailing stops
        self.high_water_marks: Dict[str, float] = {}
        
        logger.info("Risk Manager initialized")
        logger.info(f"   Max position size: ${max_position_size:,.2f}")
        logger.info(f"   Stop-loss threshold: ${stop_loss_threshold:,.2f}")
        logger.info(f"   Trailing stop: {trailing_stop_pct*100:.1f}%")
    
    def validate_new_position(self, pair: str, size: float, 
                             funding_rate: float) -> Tuple[bool, str]:
        """
        Validate a new position before opening.
        
        Args:
            pair: Trading pair
            size: Position size in USD
            funding_rate: Current funding rate
        
        Returns:
            (is_valid, reason)
        """
        # Check emergency stop
        if self.emergency_stop:
            return False, "Emergency stop activated"
        
        # Check if position already exists
        if self.position_manager.has_position(pair):
            return False, f"Position already exists for {pair}"
        
        # Check position size limit
        if size > self.max_position_size:
            return False, f"Position size ${size:,.2f} exceeds limit ${self.max_position_size:,.2f}"
        
        # Check available capital
        available = self.position_manager.get_available_capital()
        if size > available:
            return False, f"Insufficient capital: ${available:,.2f} available, ${size:,.2f} required"
        
        # Check funding rate magnitude is sufficient (positive for LONG, negative for SHORT)
        # We collect funding when: LONG with positive rate, or SHORT with negative rate
        if abs(funding_rate) < 0.00001:  # Essentially zero
            return False, f"Funding rate {funding_rate*100:.4f}% is too close to zero"
        
        # Check stop-loss hasn't been triggered
        total_pnl = self.position_manager.get_total_pnl()
        if total_pnl < -self.stop_loss_threshold:
            return False, f"Stop-loss triggered: P&L ${total_pnl:,.2f} below threshold"
        
        # Check diversification - max exposure per asset based on leverage/risk setting
        total_capital = self.position_manager.get_total_capital()
        max_exposure_per_asset = total_capital * self.max_exposure_pct
        
        if size > max_exposure_per_asset:
            return False, f"Diversification limit: ${size:,.2f} exceeds {self.max_exposure_pct*100:.0f}% of portfolio (${max_exposure_per_asset:,.2f})"
        
        return True, "Validation passed"
    
    def set_max_position_size(self, size: float):
        """Update maximum position size."""
        self.max_position_size = size
        logger.info(f"Updated max position size to ${size:,.2f}")
        
    def set_max_exposure_pct(self, pct: float):
        """Update maximum exposure percentage (leverage/diversification)."""
        self.max_exposure_pct = pct
        logger.info(f"Updated max exposure percentage to {pct*100:.1f}%")
    
    def get_leverage_for_pair(self, pair: str) -> int:
        """Get the leverage setting for a trading pair."""
        from config import config
        return config.DEFAULT_LEVERAGE.get(pair, 1)
    
    def validate_leverage(self, pair: str, leverage: int) -> tuple[bool, str]:
        """
        Validate leverage is within limits.
        
        Args:
            pair: Trading pair
            leverage: Requested leverage
        
        Returns:
            (is_valid, reason)
        """
        from config import config
        
        if leverage < 1:
            return False, "Leverage must be >= 1"
        
        if leverage > config.MAX_LEVERAGE:
            return False, f"Leverage {leverage}x exceeds max {config.MAX_LEVERAGE}x"
        
        return True, "Leverage valid"
    
    def calculate_margin_required(self, size: float, leverage: int) -> float:
        """Calculate margin needed for a leveraged position."""
        return size / leverage
    
    def check_liquidation_risk(self, pair: str) -> tuple[bool, str]:
        """
        Check if a position is approaching liquidation.
        
        Args:
            pair: Trading pair
        
        Returns:
            (should_close, reason)
        """
        from config import config
        
        position = self.position_manager.get_position(pair)
        if not position or position.leverage == 1:
            return False, "No liquidation risk"
        
        if position.is_approaching_liquidation(config.LIQUIDATION_BUFFER_PCT):
            distance = position.get_liquidation_distance_pct()
            liq_price = position.get_liquidation_price()
            return True, f"Liquidation risk: {distance:.1f}% from liquidation price ${liq_price:,.2f}"
        
        return False, "Liquidation risk acceptable"
    
    def check_stop_loss(self) -> bool:
        """
        Check if stop-loss threshold has been breached.
        
        Returns:
            True if stop-loss triggered
        """
        total_pnl = self.position_manager.get_total_pnl()
        
        if total_pnl < -self.stop_loss_threshold:
            logger.error("=" * 60)
            logger.error("🚨 STOP-LOSS TRIGGERED!")
            logger.error("=" * 60)
            logger.error(f"Total P&L: ${total_pnl:,.2f}")
            logger.error(f"Threshold: -${self.stop_loss_threshold:,.2f}")
            logger.error("=" * 60)
            return True
        
        return False
    
    def check_position_risk(self, pair: str, current_price: float) -> Tuple[bool, str]:
        """
        Check if an existing position should be closed due to risk.
        Includes trailing stop logic.
        
        Args:
            pair: Trading pair
            current_price: Current market price
        
        Returns:
            (should_close, reason)
        """
        position = self.position_manager.get_position(pair)
        if not position:
            return False, "No position"
        
        # Update P&L
        position.update_pnl(current_price)
        
        # Initialize high water mark if not exists
        if pair not in self.high_water_marks:
            self.high_water_marks[pair] = position.entry_price
        
        # Update high water mark based on position side
        if position.side == 'LONG':
            self.high_water_marks[pair] = max(self.high_water_marks[pair], current_price)
            trail_price = self.high_water_marks[pair] * (1 - self.trailing_stop_pct)
            
            if current_price < trail_price:
                return True, f"Trailing stop hit: {current_price:.2f} < {trail_price:.2f} (HWM: {self.high_water_marks[pair]:.2f})"
        
        else:  # SHORT
            self.high_water_marks[pair] = min(self.high_water_marks[pair], current_price)
            trail_price = self.high_water_marks[pair] * (1 + self.trailing_stop_pct)
            
            if current_price > trail_price:
                return True, f"Trailing stop hit: {current_price:.2f} > {trail_price:.2f} (HWM: {self.high_water_marks[pair]:.2f})"
        
        # Check individual position loss (hard stop at -20%)
        pnl_pct = position.get_pnl_percentage()
        if pnl_pct < -20:
            return True, f"Position loss {pnl_pct:.2f}% exceeds -20%"
        
        # Check if funding rate turned negative
        if position.funding_rate < 0:
            return True, "Funding rate turned negative"
        
        return False, "Position within risk limits"
    
    def remove_high_water_mark(self, pair: str):
        """Remove high water mark when position is closed."""
        if pair in self.high_water_marks:
            del self.high_water_marks[pair]
    
    def get_recommended_position_size(self, pair: str, funding_rate: float, 
                                     current_price: float) -> float:
        """
        Calculate recommended position size based on risk parameters.
        
        Args:
            pair: Trading pair
            funding_rate: Current funding rate
            current_price: Current price
        
        Returns:
            Recommended position size in USD
        """
        # Start with max position size
        size = self.max_position_size
        
        # Adjust based on available capital
        available = self.position_manager.get_available_capital()
        size = min(size, available)
        
        # Adjust based on funding rate (higher rate = larger position)
        # Scale between 50% and 100% of max size based on funding rate
        if funding_rate < 0.0001:  # 0.01%
            size *= 0.5
        elif funding_rate < 0.0005:  # 0.05%
            size *= 0.7
        elif funding_rate < 0.001:  # 0.1%
            size *= 0.85
        # else: use full size for very high funding rates
        
        # Adjust based on current portfolio exposure
        total_exposure = self.position_manager.get_total_exposure()
        total_capital = self.position_manager.get_total_capital()
        
        if total_exposure / total_capital > 0.7:  # More than 70% deployed
            size *= 0.5  # Reduce new position size
        
        return max(0, size)
    
    def activate_emergency_stop(self):
        """Activate emergency stop - prevents all new positions."""
        self.emergency_stop = True
        logger.error("=" * 60)
        logger.error("EMERGENCY STOP ACTIVATED")
        logger.error("=" * 60)
        logger.error("All new positions blocked. Close existing positions manually.")
        logger.error("=" * 60)
    
    def deactivate_emergency_stop(self):
        """Deactivate emergency stop."""
        self.emergency_stop = False
        logger.info("Emergency stop deactivated")
    
    def get_risk_metrics(self) -> dict:
        """Get current risk metrics."""
        total_capital = self.position_manager.get_total_capital()
        total_exposure = self.position_manager.get_total_exposure()
        total_pnl = self.position_manager.get_total_pnl()
        
        return {
            'total_capital': total_capital,
            'total_exposure': total_exposure,
            'exposure_pct': (total_exposure / total_capital * 100) if total_capital > 0 else 0,
            'total_pnl': total_pnl,
            'pnl_pct': (total_pnl / self.position_manager.initial_capital * 100),
            'stop_loss_threshold': -self.stop_loss_threshold,
            'distance_to_stop_loss': total_pnl + self.stop_loss_threshold,
            'emergency_stop': self.emergency_stop,
            'max_position_size': self.max_position_size,
            'available_capital': self.position_manager.get_available_capital(),
            'trailing_stop_pct': self.trailing_stop_pct * 100
        }
    
    def display_risk_status(self):
        """Display current risk status."""
        metrics = self.get_risk_metrics()
        
        logger.info("=" * 60)
        logger.info("RISK STATUS")
        logger.info("=" * 60)
        logger.info(f"Portfolio Exposure: ${metrics['total_exposure']:,.2f} ({metrics['exposure_pct']:.1f}%)")
        logger.info(f"Total P&L:          ${metrics['total_pnl']:,.2f} ({metrics['pnl_pct']:.2f}%)")
        logger.info(f"Stop-Loss Distance: ${metrics['distance_to_stop_loss']:,.2f}")
        logger.info(f"Trailing Stop:      {metrics['trailing_stop_pct']:.1f}%")
        logger.info(f"Emergency Stop:     {'ACTIVE' if metrics['emergency_stop'] else 'Inactive'}")
        logger.info("=" * 60)
