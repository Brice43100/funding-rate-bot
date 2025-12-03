"""
Unit tests for Risk Manager.
Tests validation logic, position sizing, and risk limits.
"""

import unittest
from src.risk_manager import RiskManager
from src.position_manager import PositionManager


class TestRiskManager(unittest.TestCase):
    """Test RiskManager class."""
    
    def setUp(self):
        """Set up test risk manager."""
        self.position_manager = PositionManager(initial_capital=1000.0)
        self.risk_manager = RiskManager(
            position_manager=self.position_manager,
            max_position_size=300.0,
            max_exposure_pct=0.5,
            stop_loss_threshold=100.0
        )
    
    def test_position_size_calculation(self):
        """Test position size calculation."""
        size = self.risk_manager.calculate_position_size(
            pair="BTC",
            price=100.0,
            funding_rate=0.0001
        )
        
        # Should return max position size
        self.assertEqual(size, 300.0)
    
    def test_validate_new_position_success(self):
        """Test successful position validation."""
        is_valid, reason = self.risk_manager.validate_new_position(
            pair="BTC",
            size=250.0,
            funding_rate=0.0001,
            leverage=3.0
        )
        
        self.assertTrue(is_valid)
        self.assertEqual(reason, "")
    
    def test_validate_funding_rate_too_low(self):
        """Test rejection of low funding rate."""
        is_valid, reason = self.risk_manager.validate_new_position(
            pair="BTC",
            size=250.0,
            funding_rate=0.000001,  # Too low
            leverage=3.0
        )
        
        self.assertFalse(is_valid)
        self.assertIn("too close to zero", reason)
    
    def test_validate_negative_funding_short(self):
        """Test acceptance of negative funding rate for shorts."""
        # Negative funding rate should be accepted (for shorts)
        is_valid, reason = self.risk_manager.validate_new_position(
            pair="BTC",
            size=250.0,
            funding_rate=-0.0001,  # Negative (short position)
            leverage=3.0
        )
        
        self.assertTrue(is_valid)
    
    def test_validate_insufficient_capital(self):
        """Test rejection when insufficient capital."""
        # Add a large position first
        self.position_manager.add_position(
            "ETH", "LONG", 100.0, 900.0, 0.0001, 3.0
        )
        
        # Try to add another position (should fail)
        is_valid, reason = self.risk_manager.validate_new_position(
            pair="BTC",
            size=300.0,
            funding_rate=0.0001,
            leverage=3.0
        )
        
        self.assertFalse(is_valid)
        self.assertIn("Insufficient capital", reason)
    
    def test_validate_stop_loss_triggered(self):
        """Test rejection when stop-loss is triggered."""
        # Add a losing position
        pos = self.position_manager.add_position(
            "BTC", "LONG", 100.0, 600.0, 0.0001, 3.0
        )
        
        # Simulate large loss
        pos.current_price = 80.0  # -20% price, -60% ROE with 3x
        
        # Try to add new position (should fail due to stop-loss)
        is_valid, reason = self.risk_manager.validate_new_position(
            pair="ETH",
            size=250.0,
            funding_rate=0.0001,
            leverage=2.0
        )
        
        self.assertFalse(is_valid)
        self.assertIn("Stop-loss triggered", reason)
    
    def test_validate_max_exposure(self):
        """Test rejection when max exposure exceeded."""
        # Add positions up to max exposure (50% = $500)
        self.position_manager.add_position(
            "BTC", "LONG", 100.0, 450.0, 0.0001, 3.0  # 150 margin
        )
        self.position_manager.add_position(
            "ETH", "LONG", 50.0, 450.0, 0.0001, 3.0   # 150 margin
        )
        
        # Try to add another (should fail, would exceed 50%)
        is_valid, reason = self.risk_manager.validate_new_position(
            pair="SOL",
            size=600.0,  # 200 margin with 3x
            funding_rate=0.0001,
            leverage=3.0
        )
        
        self.assertFalse(is_valid)
        self.assertIn("Max exposure", reason)
    
    def test_leverage_validation(self):
        """Test leverage validation."""
        # Valid leverage
        is_valid, reason = self.risk_manager.validate_leverage("BTC", 3.0)
        self.assertTrue(is_valid)
        
        # Invalid leverage (too high)
        is_valid, reason = self.risk_manager.validate_leverage("BTC", 15.0)
        self.assertFalse(is_valid)
        self.assertIn("exceeds maximum", reason)
    
    def test_get_leverage_for_pair(self):
        """Test getting leverage for different pairs."""
        btc_leverage = self.risk_manager.get_leverage_for_pair("BTC")
        eth_leverage = self.risk_manager.get_leverage_for_pair("ETH")
        sol_leverage = self.risk_manager.get_leverage_for_pair("SOL")
        
        # Should return configured leverages
        self.assertGreater(btc_leverage, 0)
        self.assertGreater(eth_leverage, 0)
        self.assertGreater(sol_leverage, 0)


if __name__ == '__main__':
    unittest.main()
