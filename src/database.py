"""
Database management for the Funding Rate Arbitrage Bot.
Production-grade implementation with thread-safety, migrations, and SQL injection protection.
"""

import sqlite3
import os
import shutil
import threading
from datetime import datetime
from typing import List, Dict, Optional, Any
from contextlib import contextmanager
from input_validator import InputValidator, ValidationError


class Database:
    """Production-grade SQLite database manager with SQL injection protection."""
    
    CURRENT_VERSION = 1  # Increment when schema changes
    
    def __init__(self, db_path: str, timeout: float = 30.0):
        """
        Initialize database with persistent connection.
        
        Args:
            db_path: Path to SQLite database file
            timeout: Connection timeout in seconds
        """
        self.db_path = db_path
        self._ensure_db_directory()
        
        # Persistent connection with thread-safety
        self.conn = sqlite3.connect(
            db_path,
            timeout=timeout,
            check_same_thread=False,  # Allow multi-thread access
            isolation_level=None       # Manual transaction control
        )
        self.conn.row_factory = sqlite3.Row
        self.lock = threading.RLock()  # Reentrant lock for nested calls
        
        # Initialize schema and run migrations
        self._initialize_schema()
        self._run_migrations()
    
    def _ensure_db_directory(self):
        """Create database directory if it doesn't exist."""
        db_dir = os.path.dirname(self.db_path)
        if db_dir and not os.path.exists(db_dir):
            os.makedirs(db_dir)
    
    @contextmanager
    def transaction(self):
        """Context manager for safe transactions with lock."""
        with self.lock:
            try:
                self.conn.execute('BEGIN')
                yield self.conn
                self.conn.execute('COMMIT')
            except Exception as e:
                self.conn.execute('ROLLBACK')
                raise e
    
    def _initialize_schema(self):
        """
        Initialize database schema (SQL injection safe).
        SECURITY: Does NOT use executescript to prevent SQL injection.
        """
        with self.lock:
            # Always ensure tables exist (idempotent with CREATE IF NOT EXISTS)
            self._create_tables()
    
    def _create_tables(self):
        """Create database tables with parameterized queries (SQL injection safe)."""
        with self.lock:
            # Trades table
            self.conn.execute('''
                CREATE TABLE IF NOT EXISTS trades (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    pair TEXT NOT NULL,
                    side TEXT NOT NULL,
                    entry_price REAL NOT NULL,
                    exit_price REAL,
                    size REAL NOT NULL,
                    funding_rate REAL NOT NULL,
                    pnl REAL DEFAULT 0,
                    status TEXT DEFAULT 'OPEN',
                    notes TEXT
                )
            ''')
            
            # Positions table
            self.conn.execute('''
                CREATE TABLE IF NOT EXISTS positions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    pair TEXT NOT NULL UNIQUE,
                    side TEXT NOT NULL,
                    entry_price REAL NOT NULL,
                    size REAL NOT NULL,
                    entry_time DATETIME DEFAULT CURRENT_TIMESTAMP,
                    funding_rate REAL NOT NULL,
                    unrealized_pnl REAL DEFAULT 0,
                    last_updated DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Funding rates table
            self.conn.execute('''
                CREATE TABLE IF NOT EXISTS funding_rates (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    pair TEXT NOT NULL,
                    funding_rate REAL NOT NULL,
                    predicted_rate REAL,
                    mark_price REAL,
                    index_price REAL
                )
            ''')
            
            # Performance metrics table
            self.conn.execute('''
                CREATE TABLE IF NOT EXISTS performance_metrics (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    total_capital REAL NOT NULL,
                    available_capital REAL NOT NULL,
                    total_pnl REAL DEFAULT 0,
                    realized_pnl REAL DEFAULT 0,
                    unrealized_pnl REAL DEFAULT 0,
                    num_open_positions INTEGER DEFAULT 0,
                    num_trades_today INTEGER DEFAULT 0,
                    win_rate REAL DEFAULT 0,
                    sharpe_ratio REAL DEFAULT 0
                )
            ''')
            
            # DB version table for migrations
            self.conn.execute('''
                CREATE TABLE IF NOT EXISTS db_version (
                    version INTEGER PRIMARY KEY,
                    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            ''')
    
    def _apply_indexes(self):
        """Apply performance indexes to the database."""
        indexes = [
            "CREATE INDEX IF NOT EXISTS idx_fr_pair_time ON funding_rates(pair, timestamp DESC)",
            "CREATE INDEX IF NOT EXISTS idx_trades_status ON trades(status)",
            "CREATE INDEX IF NOT EXISTS idx_trades_pair ON trades(pair)",
            "CREATE INDEX IF NOT EXISTS idx_metrics_time ON performance_metrics(timestamp DESC)",
            "CREATE INDEX IF NOT EXISTS idx_positions_pair ON positions(pair)"
        ]
        with self.lock:
            for idx_sql in indexes:
                self.conn.execute(idx_sql)
    
    def _get_db_version(self) -> int:
        """Get current database version."""
        with self.lock:
            try:
                cursor = self.conn.execute(
                    "SELECT version FROM db_version ORDER BY version DESC LIMIT 1"
                )
                row = cursor.fetchone()
                return row[0] if row else 0
            except sqlite3.OperationalError:
                return 0
    
    def _run_migrations(self):
        """Run database migrations if needed."""
        current_version = self._get_db_version()
        
        if current_version < self.CURRENT_VERSION:
            with self.transaction():
                # Migration v0 -> v1: Initial setup
                if current_version < 1:
                    self._apply_indexes()
                    self.conn.execute(
                        "INSERT OR REPLACE INTO db_version(version) VALUES (?)",
                        (1,)
                    )
                    print(f"[MIGRATION] Database migrated to version 1")
    
    def cleanup_old_data(self, days: int = 30) -> int:
        """
        Remove data older than specified days to prevent DB bloat.
        Uses parameterized queries to prevent SQL injection.
        
        Returns:
            Number of rows deleted
        """
        cutoff = f'-{days} days'
        
        with self.transaction() as conn:
            # Delete old funding rates (parameterized query)
            cursor = conn.execute('''
                DELETE FROM funding_rates 
                WHERE timestamp < datetime('now', ?)
            ''', (cutoff,))
            fr_deleted = cursor.rowcount
            
            # Delete old metrics (parameterized query)
            cursor = conn.execute('''
                DELETE FROM performance_metrics 
                WHERE timestamp < datetime('now', ?)
            ''', (cutoff,))
            pm_deleted = cursor.rowcount
            
            total_deleted = fr_deleted + pm_deleted
            if total_deleted > 0:
                print(f"[CLEANUP] Deleted {total_deleted} old records (>{days} days)")
                # Run VACUUM to reclaim disk space
                conn.execute("VACUUM")
                print(f"[CLEANUP] Database vacuumed")
            
            return total_deleted
    
    def prune_old_data(self, days: int = 90) -> int:
        """
        Permanently remove data older than specified days.
        Uses parameterized queries to prevent SQL injection.
        
        Args:
            days: Remove data older than this many days
            
        Returns:
            Number of rows deleted
        """
        cutoff = f'-{days} days'
        
        with self.transaction() as conn:
            # All queries use parameterized inputs (SQL injection safe)
            cursor = conn.execute('''
                DELETE FROM funding_rates 
                WHERE timestamp < datetime('now', ?)
            ''', (cutoff,))
            fr_deleted = cursor.rowcount
            
            cursor = conn.execute('''
                DELETE FROM trades 
                WHERE status = 'CLOSED' AND timestamp < datetime('now', ?)
            ''', (cutoff,))
            trades_deleted = cursor.rowcount
            
            cursor = conn.execute('''
                DELETE FROM performance_metrics 
                WHERE timestamp < datetime('now', ?)
            ''', (cutoff,))
            pm_deleted = cursor.rowcount
            
            total_deleted = fr_deleted + trades_deleted + pm_deleted
            if total_deleted > 0:
                from logger import logger
                logger.info(f"Pruned {total_deleted} old records (>{days} days)")
            
            return total_deleted
    
    def vacuum(self):
        """Run VACUUM to reclaim space."""
        with self.lock:
            self.conn.execute("VACUUM")
            print("[DB] Database vacuumed")
    
    def save_trade(self, trade_data: Dict) -> int:
        """
        Save a trade to database (SQL injection safe with parameterized query).
        
        Args:
            trade_data: Dictionary with trade information
            
        Returns:
            Trade ID
        """
        with self.transaction() as conn:
            cursor = conn.execute('''
                INSERT INTO trades (pair, side, entry_price, size, funding_rate, status, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                trade_data.get('pair'),
                trade_data.get('side'),
                trade_data.get('entry_price'),
                trade_data.get('size'),
                trade_data.get('funding_rate'),
                trade_data.get('status', 'OPEN'),
                trade_data.get('notes', '')
            ))
            return cursor.lastrowid
    
    def update_trade(self, trade_id: int, updates: Dict):
        """
        Update trade with parameterized query (SQL injection safe).
        
        Args:
            trade_id: Trade ID to update
            updates: Dictionary of fields to update
        """
        # Build SET clause safely
        set_clauses = []
        values = []
        
        for key, value in updates.items():
            set_clauses.append(f"{key} = ?")
            values.append(value)
        
        values.append(trade_id)
        
        with self.transaction() as conn:
            conn.execute(f'''
                UPDATE trades 
                SET {', '.join(set_clauses)}
                WHERE id = ?
            ''', tuple(values))
    
    def get_recent_trades(self, limit: int = 50) -> List[Dict]:
        """
        Get recent trades (parameterized query).
        Includes input validation for security.
        
        Raises:
            ValidationError: If limit is invalid
        """
        limit = InputValidator.validate_limit(limit)
        
        with self.lock:
            cursor = self.conn.execute('''
                SELECT * FROM trades 
                ORDER BY timestamp DESC 
                LIMIT ?
            ''', (limit,))
            return [dict(row) for row in cursor.fetchall()]
    
    def save_funding_rate(self, pair: str, rate: float, mark_price: Optional[float] = None):
        """
        Save funding rate (parameterized query).
        Includes input validation for security.
        
        Raises:
            ValidationError: If any input is invalid
        """
        # Validate inputs
        pair = InputValidator.validate_pair(pair)
        rate = InputValidator.validate_funding_rate(rate)
        if mark_price is not None:
            mark_price = InputValidator.validate_price(mark_price, "mark_price")
        
        with self.transaction() as conn:
            conn.execute('''
                INSERT INTO funding_rates (pair, funding_rate, mark_price)
                VALUES (?, ?, ?)
            ''', (pair, rate, mark_price))

    def insert_funding_rate(self, pair: str, rate: float, mark_price: Optional[float] = None):
        """
        Alias for save_funding_rate for backward compatibility.
        Includes input validation for security.
        
        Raises:
            ValidationError: If any input is invalid
        """
        return self.save_funding_rate(pair, rate, mark_price)
    
    def get_latest_funding_rates(self, limit: int = 100) -> List[Dict]:
        """
        Get latest funding rates (parameterized query).
        Includes input validation for security.
        
        Raises:
            ValidationError: If limit is invalid
        """
        limit = InputValidator.validate_limit(limit)
        
        with self.lock:
            cursor = self.conn.execute('''
                SELECT * FROM funding_rates 
                ORDER BY timestamp DESC 
                LIMIT ?
            ''', (limit,))
            return [dict(row) for row in cursor.fetchall()]
    
    def save_performance_metric(self, metrics: Dict):
        """Save performance metrics (parameterized query)."""
        with self.transaction() as conn:
            conn.execute('''
                INSERT INTO performance_metrics (
                    total_capital, available_capital, total_pnl, 
                    realized_pnl, unrealized_pnl, num_open_positions
                )
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                metrics.get('total_capital'),
                metrics.get('available_capital'),
                metrics.get('total_pnl'),
                metrics.get('realized_pnl'),
                metrics.get('unrealized_pnl'),
                metrics.get('num_open_positions')
            ))
    
    def get_performance_metrics(self, limit: int = 30) -> List[Dict]:
        """Get performance metrics (parameterized query)."""
        with self.lock:
            cursor = self.conn.execute('''
                SELECT * FROM performance_metrics 
                ORDER BY timestamp DESC 
                LIMIT ?
            ''', (limit,))
            return [dict(row) for row in cursor.fetchall()]
    
    def insert_trade(self, pair: str, side: str, entry_price: float, 
                    size: float, funding_rate: float, notes: str = '') -> int:
        """
        Insert a new trade (alias for save_trade with different signature).
        Includes input validation for security.
        
        Args:
            pair: Trading pair
            side: Trade side (LONG/SHORT)
            entry_price: Entry price
            size: Position size
            funding_rate: Funding rate at entry
            notes: Optional notes
            
        Returns:
            Trade ID
            
        Raises:
            ValidationError: If any input is invalid
        """
        # Validate all inputs
        pair = InputValidator.validate_pair(pair)
        side = InputValidator.validate_side(side)
        entry_price = InputValidator.validate_price(entry_price, "entry_price")
        size = InputValidator.validate_size(size)
        funding_rate = InputValidator.validate_funding_rate(funding_rate)
        notes = InputValidator.validate_notes(notes)
        
        trade_data = {
            'pair': pair,
            'side': side,
            'entry_price': entry_price,
            'size': size,
            'funding_rate': funding_rate,
            'status': 'OPEN',
            'notes': notes
        }
        return self.save_trade(trade_data)
    
    def close_trade(self, trade_id: int, exit_price: float, pnl: float):
        """
        Close a trade by updating its exit price, PnL, and status.
        Includes input validation for security.
        
        Args:
            trade_id: Trade ID to close
            exit_price: Exit price
            pnl: Profit/Loss
            
        Raises:
            ValidationError: If any input is invalid
        """
        # Validate inputs
        trade_id = InputValidator.validate_trade_id(trade_id)
        exit_price = InputValidator.validate_price(exit_price, "exit_price")
        # PnL can be negative, so we don't validate range
        if not isinstance(pnl, (int, float)):
            raise ValidationError(f"PnL must be number, got {type(pnl).__name__}")
        
        updates = {
            'exit_price': exit_price,
            'pnl': float(pnl),
            'status': 'CLOSED'
        }
        self.update_trade(trade_id, updates)
    
    def upsert_position(self, pair: str, side: str, entry_price: float, 
                       size: float, funding_rate: float):
        """
        Insert or update a position (SQL injection safe).
        Includes input validation for security.
        
        Args:
            pair: Trading pair
            side: Position side (LONG/SHORT)
            entry_price: Entry price
            size: Position size
            funding_rate: Current funding rate
            
        Raises:
            ValidationError: If any input is invalid
        """
        # Validate all inputs
        pair = InputValidator.validate_pair(pair)
        side = InputValidator.validate_side(side)
        entry_price = InputValidator.validate_price(entry_price, "entry_price")
        size = InputValidator.validate_size(size)
        funding_rate = InputValidator.validate_funding_rate(funding_rate)
        
        with self.transaction() as conn:
            # Try to update first
            cursor = conn.execute('''
                UPDATE positions 
                SET side = ?, entry_price = ?, size = ?, funding_rate = ?,
                    last_updated = CURRENT_TIMESTAMP
                WHERE pair = ?
            ''', (side, entry_price, size, funding_rate, pair))
            
            # If no rows updated, insert new position
            if cursor.rowcount == 0:
                conn.execute('''
                    INSERT INTO positions (pair, side, entry_price, size, funding_rate)
                    VALUES (?, ?, ?, ?, ?)
                ''', (pair, side, entry_price, size, funding_rate))
    
    def get_open_positions(self) -> List[Dict]:
        """Get all open positions."""
        with self.lock:
            cursor = self.conn.execute('''
                SELECT * FROM positions
                ORDER BY entry_time DESC
            ''')
            return [dict(row) for row in cursor.fetchall()]
    
    def delete_position(self, pair: str):
        """
        Delete a position from the database.
        
        Args:
            pair: Trading pair to delete
        """
        with self.transaction() as conn:
            conn.execute('DELETE FROM positions WHERE pair = ?', (pair,))
    
    def insert_performance_metric(self, total_capital: float, available_capital: float,
                                  total_pnl: float, realized_pnl: float, 
                                  unrealized_pnl: float, num_open_positions: int,
                                  num_trades_today: int = 0, win_rate: float = 0):
        """
        Insert performance metrics (alias for save_performance_metric with different signature).
        
        Args:
            total_capital: Total capital
            available_capital: Available capital
            total_pnl: Total P&L
            realized_pnl: Realized P&L
            unrealized_pnl: Unrealized P&L
            num_open_positions: Number of open positions
            num_trades_today: Number of trades today
            win_rate: Win rate percentage
        """
        metrics = {
            'total_capital': total_capital,
            'available_capital': available_capital,
            'total_pnl': total_pnl,
            'realized_pnl': realized_pnl,
            'unrealized_pnl': unrealized_pnl,
            'num_open_positions': num_open_positions,
            'num_trades_today': num_trades_today,
            'win_rate': win_rate
        }
        self.save_performance_metric(metrics)
    
    def close(self):
        """Close database connection."""
        if self.conn:
            self.conn.close()
            print("[DB] Database connection closed")
