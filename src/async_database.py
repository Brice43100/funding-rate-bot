"""
Async database using aiosqlite - FULLY WORKING
"""

import aiosqlite
from typing import Optional
from logger import logger


class AsyncDatabase:
    def __init__(self, db_path: str = "database/trading_bot.db"):
        self.db_path = db_path

    async def __aenter__(self):
        self.conn = await aiosqlite.connect(self.db_path)
        self.conn.row_factory = aiosqlite.Row
        await self._ensure_schema()
        logger.info(f"[DB] Async database connected: {self.db_path}")
        return self

    async def __aexit__(self, exc_type, exc, tb):
        await self.conn.close()

    async def _ensure_schema(self):
        await self.conn.executescript("""
            CREATE TABLE IF NOT EXISTS funding_rates (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT DEFAULT (datetime('now')),
                pair TEXT NOT NULL,
                funding_rate REAL NOT NULL,
                mark_price REAL
            );

            CREATE TABLE IF NOT EXISTS trades (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                pair TEXT NOT NULL,
                side TEXT NOT NULL,
                entry_price REAL,
                exit_price REAL,
                size REAL,
                pnl REAL,
                funding_rate REAL,
                status TEXT DEFAULT 'OPEN',
                notes TEXT
            );

            CREATE TABLE IF NOT EXISTS performance_metrics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT DEFAULT (datetime('now')),
                total_capital REAL,
                available_capital REAL,
                total_pnl REAL,
                realized_pnl REAL,
                unrealized_pnl REAL,
                num_open_positions INTEGER
            );
        """)
        await self.conn.commit()

    async def insert_funding_rate(self, pair: str, rate: float, mark_price: Optional[float] = None):
        async with self.conn.execute(
            "INSERT INTO funding_rates (pair, funding_rate, mark_price) VALUES (?, ?, ?)",
            (pair, rate, mark_price)
        ):
            pass
        await self.conn.commit()
    
    async def insert_performance_metrics(
        self,
        total_capital: float,
        available_capital: float,
        total_pnl: float,
        realized_pnl: float,
        unrealized_pnl: float,
        num_open_positions: int,
):
        """Insère les métriques de performance du bot pour le dashboard."""
        query = """
        INSERT INTO performance_metrics (
            timestamp, total_capital, available_capital, total_pnl, 
            realized_pnl, unrealized_pnl, num_open_positions
        ) VALUES (
            datetime('now'), ?, ?, ?, ?, ?, ?
        )
        """

        async with self.conn.execute(
            query,
            (
                total_capital,
                available_capital,
                total_pnl,
                realized_pnl,
                unrealized_pnl,
                num_open_positions,
            ),
        ):
            pass
        await self.conn.commit()
    
    async def insert_trade(
        self, 
        pair: str, 
        side: str, 
        entry_price: float, 
        size: float, 
        funding_rate: float, 
        is_simulated: bool
    ):
        """Insère les détails d'une position ouverte (simulée ou réelle) dans la DB."""
        query = """
        INSERT INTO trades (
            timestamp, pair, side, entry_price, size, funding_rate, status, notes
        ) VALUES (
            datetime('now'), ?, ?, ?, ?, ?, ?, ?
        )
        """
    
        status = 'OPEN'
        notes = "SIMULATION" if is_simulated else "LIVE"

        async with self.conn.execute(
            query, 
            (
                pair, 
                side, 
                entry_price, 
                size, 
                funding_rate, 
                status, 
                notes
            )
        ):
            pass
        await self.conn.commit()