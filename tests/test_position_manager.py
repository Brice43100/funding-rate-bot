"""
Unit tests for Position Manager.
Tests PnL calculations, liquidation logic, and position management.
"""

import unittest
from src.position_manager import PositionManager, Position


class TestPosition(unittest.TestCase):
    """Test Position class calculations."""
    
    def test_pnl_long_profit(self):
        """Test PnL calculation for profitable LONG position."""
        pos = Position(
            pair="BTC",
            side="LONG",
            entry_price=100.0,
            size=1000.0,  # $1000 position
            funding_rate=0.0001,
            leverage=3.0
        )
        pos.current_price = 110.0  # 10% price increase
        
        # With 3x leverage: 10% price move = 30% ROE
        pnl_pct = pos.get_pnl_percentage()
        self.assertAlmostEqual(pnl_pct, 30.0, places=1)
    
    def test_pnl_long_loss(self):
        """Test PnL calculation for losing LONG position."""
        pos = Position(
            pair="BTC",
            side="LONG",
            entry_price=100.0,
            size=900.0,
            funding_rate=0.0001,
            leverage=3.0
        )
        pos.current_price = 95.0  # 5% price decrease
        
        # With 3x leverage: -5% price move = -15% ROE
        pnl_pct = pos.get_pnl_percentage()
        self.assertAlmostEqual(pnl_pct, -15.0, places=1)
    
    def test_pnl_short_profit(self):
        """Test PnL calculation for profitable SHORT position."""
        pos = Position(
            pair="ETH",
            side="SHORT",
            entry_price=100.0,
            size=600.0,
            funding_rate=-0.0001,
            leverage=2.0
        )
        pos.current_price = 90.0  # 10% price decrease (profit for SHORT)
        
        # With 2x leverage: 10% price move = 20% ROE
        pnl_pct = pos.get_pnl_percentage()
        self.assertAlmostEqual(pnl_pct, 20.0, places=1)
    
    def test_liquidation_distance_long(self):
        """Test liquidation distance for LONG position."""
        pos = Position(
            pair="BTC",
            side="LONG",
            entry_price=100.0,
            size=1000.0,
            funding_rate=0.0001,
            leverage=5.0  # Higher leverage = closer to liquidation
        )
        pos.current_price = 100.0
        
        # 5x leverage: liquidation at ~20% loss
        liq_dist = pos.get_liquidation_distance_pct()
        self.assertGreater(liq_dist, 15.0)
        self.assertLess(liq_dist, 25.0)
    
    def test_liquidation_distance_short(self):
        """Test liquidation distance for SHORT position."""
        pos = Position(
            pair="ETH",
            side="SHORT",
            entry_price=100.0,
            size=600.0,
            funding_rate=-0.0001,
            leverage=3.0
        )
        pos.current_price = 100.0
        
        # 3x leverage: liquidation at ~33% gain (price increase)
        liq_dist = pos.get_liquidation_distance_pct()
        self.assertGreater(liq_dist, 25.0)
        self.assertLess(liq_dist, 40.0)
    
    def test_approaching_liquidation(self):
        """Test liquidation warning threshold."""
        pos = Position(
            pair="BTC",
            side="LONG",
            entry_price=100.0,
            size=1000.0,
            funding_rate=0.0001,
            leverage=10.0  # Very high leverage
        )
        
        # At entry price, should not be approaching liquidation
        pos.current_price = 100.0
        self.assertFalse(pos.is_approaching_liquidation())
        
        # Near liquidation (within 20% buffer)
        pos.current_price = 92.0  # ~8% loss with 10x = ~80% ROE loss
        self.assertTrue(pos.is_approaching_liquidation())


class TestPositionManager(unittest.TestCase):
    """Test PositionManager class."""
    
    def setUp(self):
        """Set up test position manager."""
        self.pm = PositionManager(initial_capital=1000.0)
    
    def test_initial_capital(self):
        """Test initial capital setup."""
        self.assertEqual(self.pm.get_total_capital(), 1000.0)
        self.assertEqual(self.pm.get_available_capital(), 1000.0)
    
    def test_add_position(self):
        """Test adding a position."""
        pos = self.pm.add_position(
            pair="BTC",
            side="LONG",
            entry_price=100.0,
            size=300.0,
            funding_rate=0.0001,
            leverage=3.0
        )
        
        self.assertIsNotNone(pos)
        self.assertEqual(len(self.pm.get_all_positions()), 1)
        # Margin used = size / leverage = 300 / 3 = 100
        self.assertEqual(self.pm.get_available_capital(), 900.0)
    
    def test_close_position(self):
        """Test closing a position."""
        # Add position
        self.pm.add_position(
            pair="BTC",
            side="LONG",
            entry_price=100.0,
            size=300.0,
            funding_rate=0.0001,
            leverage=3.0
        )
        
        # Close with profit
        pnl = self.pm.close_position("BTC", exit_price=110.0)
        
        # 10% price increase with 3x leverage = 30% ROE on $100 margin = $30
        self.assertAlmostEqual(pnl, 30.0, places=1)
        self.assertEqual(len(self.pm.get_all_positions()), 0)
        self.assertEqual(self.pm.get_available_capital(), 1030.0)
    
    def test_total_pnl(self):
        """Test total PnL calculation."""
        # Add two positions
        pos1 = self.pm.add_position("BTC", "LONG", 100.0, 300.0, 0.0001, 3.0)
        pos2 = self.pm.add_position("ETH", "LONG", 50.0, 300.0, 0.0001, 2.0)
        
        # Update prices
        pos1.current_price = 110.0  # +10%
        pos2.current_price = 55.0   # +10%
        
        total_pnl = self.pm.get_total_pnl()
        # BTC: 10% * 3x * 100 margin = 30
        # ETH: 10% * 2x * 150 margin = 30
        self.assertAlmostEqual(total_pnl, 60.0, places=1)


if __name__ == '__main__':
    unittest.main()
