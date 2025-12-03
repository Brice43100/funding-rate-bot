"""
Type definitions for the funding rate arbitrage bot.
Provides TypedDict classes for better type safety.
"""

from typing import TypedDict, Optional, Literal


class TradeDict(TypedDict):
    """Trade record structure."""
    id: int
    timestamp: str
    pair: str
    side: Literal['LONG', 'SHORT']
    entry_price: float
    exit_price: Optional[float]
    size: float
    pnl: Optional[float]
    funding_rate: float
    status: Literal['OPEN', 'CLOSED']
    notes: str


class PositionDict(TypedDict):
    """Position structure."""
    pair: str
    side: Literal['LONG', 'SHORT']
    entry_price: float
    current_price: float
    size: float
    margin_used: float
    leverage: float
    unrealized_pnl: float
    pnl_percentage: float
    funding_rate: float
    liquidation_price: float
    liquidation_distance_pct: float
    entry_time: str


class FundingRateDict(TypedDict):
    """Funding rate data structure."""
    pair: str
    funding_rate: float
    predicted_rate: Optional[float]
    mark_price: Optional[float]
    index_price: Optional[float]
    timestamp: str


class PerformanceMetricsDict(TypedDict):
    """Performance metrics structure."""
    timestamp: str
    total_capital: float
    available_capital: float
    total_pnl: float
    realized_pnl: float
    unrealized_pnl: float
    num_open_positions: int
    num_trades_today: int
    win_rate: float
    sharpe_ratio: float


class OrderResult(TypedDict):
    """Order execution result."""
    status: Literal['ok', 'error']
    order_id: Optional[str]
    filled_size: Optional[float]
    filled_price: Optional[float]
    error: Optional[str]


class StatusDict(TypedDict):
    """Bot status structure."""
    total_capital: float
    available_capital: float
    total_exposure: float
    exposure_pct: float
    total_pnl: float
    realized_pnl: float
    unrealized_pnl: float
    num_positions: int
    funding_collected: float
    running: bool


class HealthCheckDict(TypedDict):
    """Health check response structure."""
    status: Literal['healthy', 'stopped', 'unhealthy']
    engine_running: bool
    opportunities_found: int
    trades_executed: int
    timestamp: float
