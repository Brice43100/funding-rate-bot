-- Trades table: stores all executed trades
CREATE TABLE IF NOT EXISTS trades (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    pair TEXT NOT NULL,
    side TEXT NOT NULL,  -- 'LONG' or 'SHORT'
    entry_price REAL NOT NULL,
    exit_price REAL,
    size REAL NOT NULL,
    funding_rate REAL NOT NULL,
    pnl REAL DEFAULT 0,
    status TEXT DEFAULT 'OPEN',  -- 'OPEN', 'CLOSED'
    notes TEXT
);

-- Positions table: current open positions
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
);

-- Funding rates table: historical funding rate data
CREATE TABLE IF NOT EXISTS funding_rates (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    pair TEXT NOT NULL,
    funding_rate REAL NOT NULL,
    predicted_rate REAL,
    mark_price REAL,
    index_price REAL
);

-- Performance metrics table: track bot performance over time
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
);

-- Create indexes for faster queries
CREATE INDEX IF NOT EXISTS idx_trades_timestamp ON trades(timestamp);
CREATE INDEX IF NOT EXISTS idx_trades_pair ON trades(pair);
CREATE INDEX IF NOT EXISTS idx_trades_status ON trades(status);
CREATE INDEX IF NOT EXISTS idx_funding_rates_timestamp ON funding_rates(timestamp);
CREATE INDEX IF NOT EXISTS idx_funding_rates_pair ON funding_rates(pair);
CREATE INDEX IF NOT EXISTS idx_performance_timestamp ON performance_metrics(timestamp);
