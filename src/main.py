"""
Main entry point for the Funding Rate Arbitrage Bot.
Orchestrates all components and runs the bot.
"""

import asyncio
import signal
import sys
import threading
import time
from config import config
from async_database import AsyncDatabase
from database import Database
from hyperliquid_client import HyperliquidClient
from simulated_client import SimulatedHyperliquidClient
from position_manager import PositionManager
from risk_manager import RiskManager
from arbitrage_engine import ArbitrageEngine
from web_server import WebServer
from logger import logger

class FundingRateBot:
    """Main bot orchestrator."""
    
    def __init__(self):
        """Initialize all bot components."""
        print("\n" + "="*60)
        print("[START] INITIALIZING FUNDING RATE ARBITRAGE BOT")
        print("="*60 + "\n")
        
        # Validate configuration
        if not config.validate():
            print("\n[ERROR] Configuration validation failed!")
            print("Please check your .env file and ensure all required variables are set.")
            sys.exit(1)
        
        # Display configuration
        config.display()
        
        # Hybrid database architecture:
        # - async_db for arbitrage engine (high-performance concurrent operations)
        # - sync_db for web server (simple synchronous queries)
        self.async_db = AsyncDatabase(config.DATABASE_PATH)
        self.sync_db = Database(config.DATABASE_PATH)
        
        # Initialize Hyperliquid client (real or simulated)
        if config.SIMULATION_MODE:
            print("[SIMULATION] Using SIMULATED client (no real API connection)\n")
            self.client = SimulatedHyperliquidClient(
                api_url=config.HYPERLIQUID_API_URL,
                is_testnet=config.HYPERLIQUID_TESTNET
            )
        else:
            print("[API] Using REAL Hyperliquid API client\n")
            self.client = HyperliquidClient(
                private_key=config.HYPERLIQUID_PRIVATE_KEY,
                is_testnet=config.HYPERLIQUID_TESTNET
            )
        
        # Initialize position manager
        self.position_manager = PositionManager(config.INITIAL_CAPITAL)
        
        # Initialize risk manager
        self.risk_manager = RiskManager(
            max_position_size=config.MAX_POSITION_SIZE,
            stop_loss_threshold=config.STOP_LOSS_THRESHOLD
        )
        
        # Initialize arbitrage engine
        self.engine = ArbitrageEngine(
            client=self.client,
            position_manager=self.position_manager,
            risk_manager=self.risk_manager,
            db=self.async_db  # Engine uses async database
        )
        
        # Initialize web server
        self.web_server = WebServer(
            database=self.sync_db,  # Web server uses sync database
            arbitrage_engine=self.engine
        )
        
        self.engine_thread = None
        self.engine_loop = None
        self.running = False
        
        # Engine health monitoring
        self.engine_healthy = False
        self.engine_last_heartbeat = 0
        self.engine_error_count = 0
        
        print("\n[OK] All components initialized successfully!\n")
    
    def start_engine_in_thread(self):
        """Start the arbitrage engine in a separate thread with its own event loop."""
        async def run_engine_async():
            """Async function to run the engine."""
            try:
                print("\n" + "="*60)
                print("[ENGINE] Starting arbitrage engine")
                print("="*60 + "\n")
                
                # Mark engine as healthy
                self.engine_healthy = True
                self.engine_last_heartbeat = time.time()
                
                # Start the engine
                await self.engine.start()
                
                # Keep the engine running with heartbeat
                print("[ENGINE] Engine started, monitoring for opportunities...")
                
                # Start heartbeat updater
                async def update_heartbeat():
                    while self.engine_healthy:
                        self.engine_last_heartbeat = time.time()
                        await asyncio.sleep(5)
                
            except Exception as e:
                self.engine_healthy = False
                self.engine_error_count += 1
                logger.error(f"Engine error: {e}")
                print(f"[ENGINE ERROR] {e}")
                import traceback
                traceback.print_exc()
        
        def run_engine():
            """Run the engine in its own event loop using asyncio.run()."""
            print("[ENGINE-THREAD] Thread started")
            restart_delay = 5  # Start with 5s delay
            max_restart_delay = 60  # Max 60s delay
            
            while True:  # Auto-restart loop
                try:
                    asyncio.run(run_engine_async())
                except Exception as e:
                    print(f"[ENGINE-THREAD ERROR] {e}")
                    import traceback
                    traceback.print_exc()
                
                # Check if we should restart
                if not self.running:
                    print("[ENGINE-THREAD] Bot stopped, exiting thread")
                    break
                
                # Auto-restart with exponential backoff
                self.engine_error_count += 1
                print(f"[ENGINE-THREAD] Restarting in {restart_delay}s (error #{self.engine_error_count})...")
                time.sleep(restart_delay)
                
                # Exponential backoff
                restart_delay = min(restart_delay * 2, max_restart_delay)
                
                # Reset delay after successful run (if we get here after a long uptime)
                if self.engine_error_count > 5:
                    restart_delay = 5  # Reset if too many errors
        
        print("[MAIN] Starting engine thread...")
        self.engine_thread = threading.Thread(target=run_engine, daemon=True)
        self.engine_thread.start()
        print("[MAIN] Engine thread started")
        logger.info("Arbitrage engine thread started")
    
    def start(self):
        """Start the bot (Flask + Engine)."""
        self.running = True
        
        # Start the arbitrage engine in a background thread
        self.start_engine_in_thread()
        
        # Start Flask in the main thread (blocking)
        print("\n" + "="*60)
        print("[WEB] Starting dashboard web server")
        print(f"[WEB] Dashboard URL: http://localhost:{config.FLASK_PORT}")
        print("="*60 + "\n")
        print("Press Ctrl+C to stop\n")
        
        try:
            self.web_server.run()
        except KeyboardInterrupt:
            print("\n\n[STOP] Shutdown signal received...")
            self.stop()
    
    def stop(self):
        """Stop the bot gracefully."""
        logger.info("=" * 60)
        logger.info("SHUTTING DOWN BOT")
        logger.info("=" * 60)
        
        self.running = False
        
        # Stop arbitrage engine
        if self.engine_loop and self.engine_loop.is_running():
            asyncio.run_coroutine_threadsafe(self.engine.stop(), self.engine_loop)
        
        # Backup database before shutdown
        try:
            backup_path = self.sync_db.backup()
            logger.info(f"Database backed up to: {backup_path}")
        except Exception as e:
            logger.error(f"Failed to backup database: {e}")
        
        # Close database connections
        self.sync_db.close()
        # Note: async_db is closed via context manager in engine
        
        # Display final summary
        self.position_manager.display_summary()
        
        logger.info("Bot stopped successfully")
        logger.info("=" * 60)

def signal_handler(signum, frame):
    """Handle shutdown signals gracefully."""
    logger.warning(f"Received signal {signum}, initiating graceful shutdown...")
    sys.exit(0)

def main():
    """Main entry point."""
    # Setup signal handlers for graceful shutdown
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # Create and start bot
    try:
        bot = FundingRateBot()
        bot.start()
    except KeyboardInterrupt:
        logger.info("Exiting...")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        print(f"[ERROR] Fatal error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
