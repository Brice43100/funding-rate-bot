"""
Diagnostic de connexion Hyperliquid
"""
import asyncio
import sys
sys.path.insert(0, 'src')

from hyperliquid_client import HyperliquidClient
from config import config

async def test_connection():
    print("=" * 60)
    print("HYPERLIQUID CONNECTION DIAGNOSTIC")
    print("=" * 60)
    print()
    
    print(f"Mode: {'TESTNET' if config.HYPERLIQUID_TESTNET else 'MAINNET'}")
    print(f"API URL: {config.HYPERLIQUID_API_URL}")
    print(f"Private key configured: {'Yes' if config.HYPERLIQUID_PRIVATE_KEY else 'No'}")
    print()
    
    if not config.HYPERLIQUID_PRIVATE_KEY:
        print("[ERROR] No private key configured!")
        print("Please set HYPERLIQUID_PRIVATE_KEY in your .env file")
        return
    
    print("Creating client...")
    client = HyperliquidClient(
        private_key=config.HYPERLIQUID_PRIVATE_KEY,
        is_testnet=config.HYPERLIQUID_TESTNET
    )
    
    print(f"User address: {client.user_address}")
    print()
    
    print("Testing WebSocket connection...")
    try:
        await client.connect_websocket()
        print("[OK] WebSocket connected!")
        print()
        
        print("Testing funding rate query for BTC...")
        funding_rate = await client.get_funding_rate("BTC")
        if funding_rate is not None:
            print(f"[OK] BTC funding rate: {funding_rate:.6f}")
        else:
            print("[ERROR] Could not retrieve funding rate")
        print()
        
        print("Testing user state query...")
        user_state = await client.get_user_state(client.user_address)
        if user_state:
            print(f"[OK] User state retrieved")
            print(f"Keys: {list(user_state.keys())[:5]}")
        else:
            print("[ERROR] Could not retrieve user state")
        
    except Exception as e:
        print(f"[ERROR] Connection failed: {e}")
        import traceback
        traceback.print_exc()
    finally:
        await client.close()
    
    print()
    print("=" * 60)

if __name__ == "__main__":
    asyncio.run(test_connection())
