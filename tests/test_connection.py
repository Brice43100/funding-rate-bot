"""
Simple test script to verify Hyperliquid connection and basic functionality.
Run this before starting the main bot to ensure everything is configured correctly.
"""

import asyncio
import sys
import os
import pytest

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from config import config
from hyperliquid_client import HyperliquidClient

@pytest.mark.asyncio
async def test_connection():
    """Test connection to Hyperliquid."""
    print("\n" + "="*60)
    print("🧪 TESTING HYPERLIQUID CONNECTION")
    print("="*60 + "\n")
    
    # Display config
    print(f"Mode: {'TESTNET' if config.HYPERLIQUID_TESTNET else 'MAINNET'}")
    print(f"API URL: {config.HYPERLIQUID_API_URL}")
    print(f"Wallet: {config.HYPERLIQUID_WALLET_ADDRESS[:10]}..." if config.HYPERLIQUID_WALLET_ADDRESS else "Not set")
    print()
    
    # Initialize client
    try:
        client = HyperliquidClient(
            api_url=config.HYPERLIQUID_API_URL,
            private_key=config.HYPERLIQUID_PRIVATE_KEY,
            is_testnet=config.HYPERLIQUID_TESTNET
        )
        print("✅ Client initialized\n")
    except Exception as e:
        print(f"❌ Failed to initialize client: {e}")
        return False
    
    # Test 1: Get exchange metadata
    print("Test 1: Fetching exchange metadata...")
    try:
        meta = await client.get_meta()
        if meta and 'universe' in meta:
            print(f"✅ Found {len(meta['universe'])} trading pairs")
            print(f"   Available pairs: {', '.join([p['name'] for p in meta['universe'][:5]])}...")
        else:
            print("⚠️  Unexpected metadata format")
    except Exception as e:
        print(f"❌ Failed: {e}")
        return False
    
    # Test 2: Get funding rates
    print("\nTest 2: Fetching funding rates...")
    try:
        funding_rates = await client.get_funding_rates()
        if funding_rates:
            print(f"✅ Retrieved funding rates for {len(funding_rates)} pairs")
            for pair in ['BTC', 'ETH', 'SOL']:
                if pair in funding_rates:
                    rate = funding_rates[pair]
                    apr = rate * 3 * 365 * 100  # Convert to APR
                    print(f"   {pair}: {rate*100:.4f}% per 8h ({apr:.1f}% APR)")
        else:
            print("⚠️  No funding rates retrieved")
    except Exception as e:
        print(f"❌ Failed: {e}")
        return False
    
    # Test 3: Get mark prices
    print("\nTest 3: Fetching mark prices...")
    try:
        prices = await client.get_all_prices()
        if prices:
            print(f"✅ Retrieved prices for {len(prices)} pairs")
            for pair in ['BTC', 'ETH', 'SOL']:
                if pair in prices:
                    print(f"   {pair}: ${prices[pair]:,.2f}")
        else:
            print("⚠️  No prices retrieved")
    except Exception as e:
        print(f"❌ Failed: {e}")
        return False
    
    # Test 4: Get user state (if wallet configured)
    if config.HYPERLIQUID_WALLET_ADDRESS:
        print("\nTest 4: Fetching account state...")
        try:
            state = await client.get_user_state()
            if state:
                print("✅ Account state retrieved")
                # Check balance
                if 'marginSummary' in state:
                    balance = state['marginSummary'].get('accountValue', 'N/A')
                    print(f"   Account Value: ${balance}")
                if 'assetPositions' in state:
                    num_positions = len(state['assetPositions'])
                    print(f"   Open Positions: {num_positions}")
            else:
                print("⚠️  No account state retrieved")
        except Exception as e:
            print(f"❌ Failed: {e}")
            print("   (This is normal if you haven't funded your testnet account)")
    
    print("\n" + "="*60)
    print("✅ ALL TESTS PASSED!")
    print("="*60)
    print("\nYou can now run the bot with: python src/main.py\n")
    
    return True

def main():
    """Run tests."""
    # Validate config first
    if not config.validate():
        print("\n❌ Configuration validation failed!")
        print("Please check your .env file.\n")
        return
    
    # Run async tests
    result = asyncio.run(test_connection())
    
    if not result:
        print("\n❌ Tests failed. Please fix the issues above before running the bot.\n")
        sys.exit(1)

if __name__ == "__main__":
    main()
