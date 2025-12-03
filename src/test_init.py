"""Minimal test to debug bot startup issue."""
import sys
print("[TEST] Script started")

try:
    print("[TEST] Importing modules...")
    from config import config
    from database import Database
    from simulated_client import SimulatedHyperliquidClient
    from position_manager import PositionManager
    from risk_manager import RiskManager
    from arbitrage_engine import ArbitrageEngine
    from web_server import WebServer
    from logger import logger
    print("[TEST] All imports successful")
    
    print("[TEST] Creating database...")
    db = Database(config.DATABASE_PATH)
    print("[TEST] Database created")
    
    print("[TEST] Creating simulated client...")
    client = SimulatedHyperliquidClient(
        api_url=config.HYPERLIQUID_API_URL,
        is_testnet=config.HYPERLIQUID_TESTNET
    )
    print("[TEST] Client created")
    
    print("[TEST] Creating position manager...")
    pm = PositionManager(config.INITIAL_CAPITAL)
    print("[TEST] Position manager created")
    
    print("[TEST] Creating risk manager...")
    rm = RiskManager(
        position_manager=pm,
        max_position_size=config.MAX_POSITION_SIZE,
        stop_loss_threshold=config.STOP_LOSS_THRESHOLD
    )
    print("[TEST] Risk manager created")
    
    print("[TEST] Creating arbitrage engine...")
    engine = ArbitrageEngine(
        client=client,
        position_manager=pm,
        risk_manager=rm,
        database=db
    )
    print("[TEST] Arbitrage engine created")
    
    print("[TEST] Creating web server...")
    ws = WebServer(
        position_manager=pm,
        risk_manager=rm,
        database=db,
        arbitrage_engine=engine
    )
    print("[TEST] Web server created")
    
    print("[TEST] ALL COMPONENTS CREATED SUCCESSFULLY!")
    
except Exception as e:
    print(f"[TEST ERROR] {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
