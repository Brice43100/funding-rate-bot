"""
Encryption utility for secure private key storage using Fernet.
Simple, effective, and sufficient for AUM up to 7-8 figures.
"""

import os
from cryptography.fernet import Fernet
from typing import Optional


class KeyEncryption:
    """Handle encryption/decryption of private keys using Fernet."""
    
    def __init__(self):
        """Initialize with master key from environment."""
        self.master_key = os.getenv('FERNET_MASTER_KEY')
        
        if self.master_key:
            try:
                self.cipher = Fernet(self.master_key.encode())
            except Exception as e:
                print(f"[ERROR] Invalid FERNET_MASTER_KEY: {e}")
                self.cipher = None
        else:
            self.cipher = None
    
    @staticmethod
    def generate_master_key() -> str:
        """Generate a new Fernet master key."""
        return Fernet.generate_key().decode()
    
    def encrypt_key(self, private_key: str) -> str:
        """
        Encrypt a private key.
        
        Args:
            private_key: Raw private key (0x...)
            
        Returns:
            Encrypted key as base64 string
        """
        if not self.cipher:
            raise ValueError("No master key configured")
        
        encrypted = self.cipher.encrypt(private_key.encode())
        return encrypted.decode()
    
    def decrypt_key(self, encrypted_key: str) -> str:
        """
        Decrypt a private key.
        
        Args:
            encrypted_key: Encrypted key (base64)
            
        Returns:
            Decrypted private key
        """
        if not self.cipher:
            raise ValueError("No master key configured")
        
        decrypted = self.cipher.decrypt(encrypted_key.encode())
        return decrypted.decode()
    
    def get_private_key(self, encrypted: bool = True) -> Optional[str]:
        """
        Get private key from environment, decrypting if needed.
        
        Args:
            encrypted: Whether the key in env is encrypted
            
        Returns:
            Decrypted private key or None
        """
        key = os.getenv('HYPERLIQUID_PRIVATE_KEY')
        
        if not key:
            return None
        
        # If key starts with 0x, it's not encrypted
        if key.startswith('0x'):
            print("[WARNING] Private key is NOT encrypted in .env")
            print("[WARNING] Run encrypt_key.py to encrypt it")
            return key
        
        # Otherwise, decrypt it
        if encrypted and self.cipher:
            try:
                return self.decrypt_key(key)
            except Exception as e:
                print(f"[ERROR] Failed to decrypt private key: {e}")
                return None
        
        return key


# Singleton instance
_encryption = None

def get_encryption() -> KeyEncryption:
    """Get singleton encryption instance."""
    global _encryption
    if _encryption is None:
        _encryption = KeyEncryption()
    return _encryption
