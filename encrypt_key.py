"""
Helper script to encrypt your private key.
Run this once to encrypt your key, then update .env with the encrypted version.
"""

import os
import sys
from cryptography.fernet import Fernet

def main():
    print("=" * 60)
    print("PRIVATE KEY ENCRYPTION TOOL")
    print("=" * 60)
    print()
    
    # Check if master key exists
    master_key = os.getenv('FERNET_MASTER_KEY')
    
    if not master_key:
        print("[STEP 1] Generate master key")
        master_key = Fernet.generate_key().decode()
        print(f"\nGenerated master key:")
        print(f"  {master_key}")
        print(f"\nAdd this to your .env file:")
        print(f"  FERNET_MASTER_KEY={master_key}")
        print()
    else:
        print(f"[STEP 1] Using existing master key from .env")
        print()
    
    # Get private key to encrypt
    print("[STEP 2] Enter your private key to encrypt:")
    private_key = input("Private key (0x...): ").strip()
    
    if not private_key:
        print("[ERROR] No private key provided")
        return
    
    # Encrypt
    cipher = Fernet(master_key.encode())
    encrypted = cipher.encrypt(private_key.encode()).decode()
    
    print()
    print("[STEP 3] Encrypted key generated!")
    print(f"\nEncrypted key:")
    print(f"  {encrypted}")
    print()
    print("Update your .env file:")
    print(f"  HYPERLIQUID_PRIVATE_KEY={encrypted}")
    print()
    print("=" * 60)
    print("IMPORTANT: Keep your FERNET_MASTER_KEY secure!")
    print("If you lose it, you cannot decrypt your private key.")
    print("=" * 60)

if __name__ == "__main__":
    main()
