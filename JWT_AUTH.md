# JWT Authentication - Quick Start

## Default Credentials

**Username**: `admin`  
**Password**: `admin`

⚠️ **Change this immediately in production!**

## Login Flow

### 1. Login (Get Tokens)

```bash
curl -X POST https://localhost:5000/api/login \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "admin"}'
```

Response:
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "user": {
    "username": "admin",
    "role": "admin",
    "email": "admin@localhost"
  }
}
```

### 2. Use Access Token

```bash
curl https://localhost:5000/api/status \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### 3. Refresh Token (when access expires)

```bash
curl -X POST https://localhost:5000/api/refresh \
  -H "Authorization: Bearer YOUR_REFRESH_TOKEN"
```

## Token Lifetimes

- **Access Token**: 1 hour
- **Refresh Token**: 30 days

## User Management

### Create New User

```python
from user_manager import UserManager

um = UserManager()
um.create_user("trader1", "secure_password", role="user", email="trader1@example.com")
```

### Change Password

```python
um.change_password("admin", "new_secure_password")
```

### Delete User

```python
um.delete_user("trader1")
```

## Frontend Integration

```javascript
// Login
const response = await fetch('https://localhost:5000/api/login', {
  method: 'POST',
  headers: {'Content-Type': 'application/json'},
  body: JSON.stringify({username: 'admin', password: 'admin'})
});

const {access_token, refresh_token} = await response.json();

// Store tokens
localStorage.setItem('access_token', access_token);
localStorage.setItem('refresh_token', refresh_token);

// Use token for API calls
const statusResponse = await fetch('https://localhost:5000/api/status', {
  headers: {'Authorization': `Bearer ${access_token}`}
});
```

## Security Notes

1. **HTTPS Required**: JWT tokens must be transmitted over HTTPS
2. **Token Storage**: Store tokens securely (httpOnly cookies or secure storage)
3. **Logout**: Client should discard tokens on logout
4. **Refresh Strategy**: Refresh access token before it expires

## Multi-User Ready

The system is now ready for multiple users:
- Each user has their own credentials
- Role-based access (admin/user) ready for implementation
- File-based storage (can migrate to DB later)
