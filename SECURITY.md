# 🔐 SECURITY BEST PRACTICES - PRODUCTION DEPLOYMENT

## ⚠️ CRITICAL: Private Key Management

### Current Implementation (DEVELOPMENT ONLY)
The bot currently loads the private key from environment variables:
```bash
HYPERLIQUID_PRIVATE_KEY=0x...
```

**This is NOT secure for production!**

### Production Recommendations

#### 1. **Hardware Security Module (HSM)** ⭐ RECOMMENDED
- Use AWS CloudHSM, Azure Key Vault HSM, or hardware wallets
- Private key never leaves the secure enclave
- Signing happens inside the HSM

#### 2. **Key Management Service (KMS)**
- AWS KMS, Google Cloud KMS, Azure Key Vault
- Encrypted at rest, access controlled via IAM
- Audit logs for all key usage

#### 3. **API Keys with Limited Permissions**
- Use Hyperliquid API keys (if available) instead of private keys
- Limit permissions: trading only, NO withdrawals
- Rotate keys regularly (every 30-90 days)

#### 4. **Separate Hot/Cold Wallets**
- **Hot wallet**: Minimal funds for trading only
- **Cold wallet**: Majority of funds, offline storage
- Transfer profits from hot to cold regularly

### Security Measures Implemented

✅ **Address Masking**: Wallet address masked in logs (`0x1234...abcd`)
✅ **Security Warnings**: Alerts when using MAINNET with private key
✅ **Environment Variables**: Key not hardcoded in source
✅ **HTTPS**: Encrypted communication for dashboard

### Additional Recommendations

1. **Network Security**
   - Run bot in private VPC/subnet
   - Firewall: Allow only necessary outbound connections
   - No inbound connections except localhost

2. **Access Control**
   - Principle of least privilege
   - Separate credentials for monitoring vs trading
   - Multi-factor authentication for server access

3. **Monitoring & Alerts**
   - Alert on unusual trading activity
   - Monitor for unauthorized access attempts
   - Regular security audits

4. **Disaster Recovery**
   - Backup strategy for configuration (NOT keys!)
   - Emergency shutdown procedure
   - Incident response plan

### Example: AWS KMS Integration (Future Enhancement)

```python
import boto3

def get_private_key_from_kms():
    kms = boto3.client('kms')
    response = kms.decrypt(
        CiphertextBlob=encrypted_key_from_env,
        KeyId='your-kms-key-id'
    )
    return response['Plaintext']
```

### Compliance Checklist

- [ ] Private key stored in HSM/KMS (not .env file)
- [ ] API keys used instead of private key (if possible)
- [ ] Hot wallet has minimal funds (<1% of portfolio)
- [ ] Regular key rotation schedule
- [ ] Withdrawal permissions disabled on trading keys
- [ ] Server hardened (firewall, no SSH password auth)
- [ ] Monitoring alerts configured
- [ ] Incident response plan documented

**Remember**: If your server is compromised, assume your funds are at risk. Defense in depth is essential.
