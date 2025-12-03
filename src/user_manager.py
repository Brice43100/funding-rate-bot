"""
User management for multi-user support.
Simple file-based user store for now, can be migrated to DB later.
"""

import json
import os
import secrets
from typing import Optional, Dict
from werkzeug.security import generate_password_hash, check_password_hash


class UserManager:
    """Manage users for JWT authentication."""
    
    def __init__(self, users_file: str = "data/users.json"):
        """Initialize user manager."""
        self.users_file = users_file
        self._ensure_users_file()
        self.users = self._load_users()
    
    def _ensure_users_file(self):
        """Ensure users file and directory exist with SECURE default password."""
        os.makedirs(os.path.dirname(self.users_file), exist_ok=True)
        if not os.path.exists(self.users_file):
            # Generate STRONG random password for admin (NOT admin:admin!)
            admin_password = secrets.token_urlsafe(16)
            
            default_users = {
                "admin": {
                    "password_hash": generate_password_hash(admin_password),
                    "role": "admin",
                    "email": "admin@localhost"
                }
            }
            
            with open(self.users_file, 'w') as f:
                json.dump(default_users, f, indent=2)
            
            # Save password to secure file (one-time)
            password_file = "data/.admin_password"
            with open(password_file, 'w') as f:
                f.write(f"ADMIN PASSWORD (save this securely, then delete this file):\n")
                f.write(f"Username: admin\n")
                f.write(f"Password: {admin_password}\n")
            
            print(f"[SECURITY] Admin user created with STRONG random password")
            print(f"[SECURITY] Password saved to: {password_file}")
            print(f"[SECURITY] CRITICAL: Save password and delete {password_file} immediately!")
    
    def _load_users(self) -> Dict:
        """Load users from file."""
        with open(self.users_file, 'r') as f:
            return json.load(f)
    
    def _save_users(self):
        """Save users to file."""
        with open(self.users_file, 'w') as f:
            json.dump(self.users, f, indent=2)
    
    def authenticate(self, username: str, password: str) -> bool:
        """Authenticate a user."""
        user = self.users.get(username)
        if not user:
            return False
        return check_password_hash(user['password_hash'], password)
    
    def get_user(self, username: str) -> Optional[Dict]:
        """Get user info (without password hash)."""
        user = self.users.get(username)
        if not user:
            return None
        return {
            "username": username,
            "role": user.get("role", "user"),
            "email": user.get("email", "")
        }
    
    def create_user(self, username: str, password: str, role: str = "user", email: str = "") -> bool:
        """Create a new user."""
        if username in self.users:
            return False
        
        self.users[username] = {
            "password_hash": generate_password_hash(password),
            "role": role,
            "email": email
        }
        self._save_users()
        return True
    
    def delete_user(self, username: str) -> bool:
        """Delete a user."""
        if username not in self.users:
            return False
        
        del self.users[username]
        self._save_users()
        return True
    
    def change_password(self, username: str, new_password: str) -> bool:
        """Change user password."""
        if username not in self.users:
            return False
        
        self.users[username]['password_hash'] = generate_password_hash(new_password)
        self._save_users()
        return True
