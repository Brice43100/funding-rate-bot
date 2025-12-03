"""Patch script to mask wallet address in hyperliquid_client.py"""

with open('src/hyperliquid_client.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Find and replace the wallet address logging
old_code = '''        print(f"[OK] Hyperliquid client initialized ({'TESTNET' if is_testnet else 'MAINNET'})")
        if self.address:
            print(f"   Wallet: {self.address}")'''

new_code = '''        print(f"[OK] Hyperliquid client initialized ({'TESTNET' if is_testnet else 'MAINNET'})")
        if self.address:
            # Mask address for security (show only first 6 and last 4 chars)
            masked_address = f"{self.address[:6]}...{self.address[-4:]}"
            print(f"   Wallet: {masked_address}")
            if not is_testnet:
                print(f"   [SECURITY WARNING] Using MAINNET with private key")
                print(f"   [SECURITY WARNING] Ensure key is stored securely (HSM/Vault recommended)")'''

if old_code in content:
    content = content.replace(old_code, new_code)
    with open('src/hyperliquid_client.py', 'w', encoding='utf-8') as f:
        f.write(content)
    print("SUCCESS: Address masking added to hyperliquid_client.py")
else:
    print("ERROR: Pattern not found in file")
