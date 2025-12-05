"""
Diagnostic complet de la connexion Hyperliquid Testnet.
Teste toutes les fonctions critiques.
"""

import asyncio
import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from hyperliquid_client import HyperliquidClient
from config import config

async def test_hyperliquid_connection():
    """Test complet de la connexion Hyperliquid."""
    
    print("\n" + "="*60)
    print("[DIAGNOSTIC] HYPERLIQUID TESTNET CONNECTION TEST")
    print("="*60 + "\n")
    
    # Initialize client
    print("1. Initializing Hyperliquid client...")
    client = HyperliquidClient(
        api_url=config.HYPERLIQUID_API_URL,
        private_key=config.HYPERLIQUID_PRIVATE_KEY,
        is_testnet=config.HYPERLIQUID_TESTNET
    )
    print(f"   ✅ Client initialized")
    print(f"   📍 API URL: {client.api_url}")
    print(f"   👛 Wallet: {client.address}\n")
    
    # Test 1: Get user state
    print("2️⃣ Testing get_user_state()...")
    try:
        user_state = await client.get_user_state()
        print(f"   ✅ get_user_state() SUCCESS")
        print(f"   📊 Response keys: {list(user_state.keys()) if user_state else 'None'}")
        
        if user_state and 'marginSummary' in user_state:
            balance = float(user_state['marginSummary']['accountValue'])
            print(f"   💰 Account Balance: ${balance:.2f}")
        else:
            print(f"   ⚠️  No marginSummary found")
            print(f"   📄 Full response: {user_state}")
    except Exception as e:
        print(f"   ❌ get_user_state() FAILED: {e}")
        import traceback
        traceback.print_exc()
    
    print()
    
    # Test 2: Get funding rates
    print("3️⃣ Testing get_funding_rate()...")
    for pair in ['BTC', 'ETH', 'SOL']:
        try:
            # Check if method exists
            if hasattr(client, 'get_funding_rate'):
                funding_rate = await client.get_funding_rate(pair)
                print(f"   ✅ {pair}: {funding_rate:.6f} ({funding_rate*100:.4f}%)")
            else:
                print(f"   ❌ Method get_funding_rate() does NOT exist!")
                break
        except Exception as e:
            print(f"   ❌ {pair} FAILED: {e}")
    
    print()
    
    # Test 3: Get current price
    print("4️⃣ Testing get_current_price()...")
    for pair in ['BTC', 'ETH', 'SOL']:
        try:
            if hasattr(client, 'get_current_price'):
                price = await client.get_current_price(pair)
                print(f"   ✅ {pair}: ${price:,.2f}")
            else:
                print(f"   ❌ Method get_current_price() does NOT exist!")
                break
        except Exception as e:
            print(f"   ❌ {pair} FAILED: {e}")
    
    print()
    
    # Test 4: WebSocket connection
    print("5️⃣ Testing WebSocket connection...")
    try:
        await client.connect_websocket()
        print(f"   ✅ WebSocket connected: {client.ws_connected}")
    except Exception as e:
        print(f"   ❌ WebSocket FAILED: {e}")
    
    print()
    
    # Summary
    print("="*60)
    print("📋 DIAGNOSTIC SUMMARY")
    print("="*60)
    print(f"API URL: {client.api_url}")
    print(f"Wallet: {client.address}")
    print(f"Testnet: {client.is_testnet}")
    print("="*60 + "\n")

if __name__ == "__main__":
    asyncio.run(test_hyperliquid_connection())
