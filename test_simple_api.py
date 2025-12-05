"""Simple Hyperliquid API test with timeout."""
import asyncio
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from hyperliquid_client import HyperliquidClient
from config import config

async def test_api():
    print("\n" + "="*60)
    print("[TEST] Hyperliquid Testnet API")
    print("="*60 + "\n")
    
    client = HyperliquidClient(
        api_url=config.HYPERLIQUID_API_URL,
        private_key=config.HYPERLIQUID_PRIVATE_KEY,
        is_testnet=config.HYPERLIQUID_TESTNET
    )
    
    print(f"Client initialized")
    print(f"API URL: {client.api_url}")
    print(f"Wallet: {client.address}\n")
    
    # Test get_user_state with timeout
    print("Testing get_user_state()...")
    try:
        user_state = await asyncio.wait_for(
            client.get_user_state(),
            timeout=10.0
        )
        print(f"SUCCESS!")
        print(f"Response: {user_state}")
    except asyncio.TimeoutError:
        print(f"TIMEOUT after 10 seconds")
    except Exception as e:
        print(f"ERROR: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_api())
