# 🔒 Guide HTTPS - Configuration et Utilisation

## 📋 Vue d'ensemble

Le serveur web du bot supporte maintenant **HTTPS obligatoire en production** avec les fonctionnalités suivantes :

✅ **HTTPS enforcement** - Refuse de démarrer en production sans certificats  
✅ **HSTS headers** - Force HTTPS dans les navigateurs  
✅ **Secure cookies** - Cookies avec flags Secure, HttpOnly, SameSite  
✅ **Security headers** - CSP, X-Frame-Options, X-Content-Type-Options, etc.  
✅ **Certificate validation** - Vérifie l'expiration et les permissions  
✅ **Dev/Prod modes** - Flexibilité pour développement

## 🚀 Démarrage rapide

### Développement (HTTP autorisé)

```bash
# Générer des certificats auto-signés (optionnel)
python generate_cert.py

# Démarrer en mode développement
set ENVIRONMENT=development
python src/main.py
```

### Production (HTTPS obligatoire)

```bash
# 1. Générer ou obtenir des certificats SSL
python generate_cert.py  # Pour test
# OU
certbot certonly --standalone -d votredomaine.com  # Pour production

# 2. Configurer les variables d'environnement
set ENVIRONMENT=production
set SSL_CERT_PATH=cert.pem
set SSL_KEY_PATH=key.pem

# 3. Démarrer le serveur
python src/main.py
```

## 🔐 Génération de certificats

### Option 1 : Certificats auto-signés (développement/test)

```bash
# Générer les certificats
python generate_cert.py

# Voir les informations du certificat
python generate_cert.py --info
```

**Fichiers générés :**
- `cert.pem` - Certificat public
- `key.pem` - Clé privée (à protéger !)

**⚠️ Avertissement navigateur :**
Les certificats auto-signés déclenchent un avertissement de sécurité dans les navigateurs. C'est normal pour le développement.

**Comment contourner l'avertissement :**
- **Chrome/Edge** : Cliquez sur "Avancé" → "Continuer vers localhost"
- **Firefox** : Cliquez sur "Avancé" → "Accepter le risque"

### Option 2 : Let's Encrypt (production)

```bash
# Installer certbot
# Windows : https://certbot.eff.org/instructions
# Linux : sudo apt-get install certbot

# Générer le certificat (nécessite un domaine public)
certbot certonly --standalone -d votredomaine.com

# Les certificats seront dans :
# /etc/letsencrypt/live/votredomaine.com/fullchain.pem
# /etc/letsencrypt/live/votredomaine.com/privkey.pem

# Configurer les variables d'environnement
set SSL_CERT_PATH=/etc/letsencrypt/live/votredomaine.com/fullchain.pem
set SSL_KEY_PATH=/etc/letsencrypt/live/votredomaine.com/privkey.pem
```

**Renouvellement automatique :**
```bash
# Tester le renouvellement
certbot renew --dry-run

# Configurer le renouvellement automatique (cron)
0 0 * * * certbot renew --quiet
```

## ⚙️ Variables d'environnement

| Variable | Valeurs | Défaut | Description |
|----------|---------|--------|-------------|
| `ENVIRONMENT` | `development` ou `production` | `production` | Mode d'exécution |
| `SSL_CERT_PATH` | Chemin vers certificat | `cert.pem` | Fichier certificat |
| `SSL_KEY_PATH` | Chemin vers clé privée | `key.pem` | Fichier clé privée |

### Exemples de configuration

**Windows (PowerShell) :**
```powershell
$env:ENVIRONMENT='production'
$env:SSL_CERT_PATH='C:\certs\cert.pem'
$env:SSL_KEY_PATH='C:\certs\key.pem'
python src/main.py
```

**Linux/Mac (Bash) :**
```bash
export ENVIRONMENT=production
export SSL_CERT_PATH=/path/to/cert.pem
export SSL_KEY_PATH=/path/to/key.pem
python src/main.py
```

**Fichier .env (recommandé) :**
```bash
# .env
ENVIRONMENT=production
SSL_CERT_PATH=cert.pem
SSL_KEY_PATH=key.pem
```

Puis charger avec `python-dotenv` :
```python
from dotenv import load_dotenv
load_dotenv()
```

## 🔍 Modes de fonctionnement

### Mode Développement (`ENVIRONMENT=development`)

**Comportement :**
- ✅ HTTP autorisé si pas de certificats
- ✅ HTTPS utilisé si certificats disponibles
- ⚠️ Avertissements de sécurité affichés
- ⚠️ Debug mode activé

**Utilisation :**
```bash
set ENVIRONMENT=development
python src/main.py
```

**Accès :**
- HTTP : `http://localhost:5000`
- HTTPS : `https://localhost:5000` (si certificats présents)

### Mode Production (`ENVIRONMENT=production`)

**Comportement :**
- 🔒 HTTPS **OBLIGATOIRE**
- 🔒 Refuse de démarrer sans certificats valides
- 🔒 HSTS headers activés
- 🔒 Secure cookies activés
- 🔒 Redirection HTTP → HTTPS
- ❌ Debug mode désactivé

**Utilisation :**
```bash
set ENVIRONMENT=production
set SSL_CERT_PATH=cert.pem
set SSL_KEY_PATH=key.pem
python src/main.py
```

**Accès :**
- HTTPS uniquement : `https://votredomaine.com:5000`

## 🛡️ Fonctionnalités de sécurité

### 1. HSTS (HTTP Strict Transport Security)

Force les navigateurs à utiliser HTTPS pendant 1 an :

```
Strict-Transport-Security: max-age=31536000; includeSubDomains; preload
```

**Effet :** Le navigateur refuse automatiquement les connexions HTTP.

### 2. Secure Cookies

Tous les cookies (JWT, session) sont sécurisés :

```python
JWT_COOKIE_SECURE = True        # Envoyé uniquement via HTTPS
JWT_COOKIE_CSRF_PROTECT = True  # Protection CSRF
SESSION_COOKIE_HTTPONLY = True  # Inaccessible en JavaScript
SESSION_COOKIE_SAMESITE = 'Strict'  # Protection CSRF
```

### 3. Security Headers

Headers de sécurité ajoutés automatiquement :

| Header | Valeur | Protection |
|--------|--------|------------|
| `X-Frame-Options` | `DENY` | Clickjacking |
| `X-Content-Type-Options` | `nosniff` | MIME sniffing |
| `X-XSS-Protection` | `1; mode=block` | XSS |
| `Content-Security-Policy` | `default-src 'self'...` | Injection de code |
| `Referrer-Policy` | `strict-origin-when-cross-origin` | Fuite d'info |
| `Permissions-Policy` | `geolocation=()...` | Permissions |

### 4. Certificate Validation

Validation automatique des certificats :

- ✅ Vérification de l'existence
- ✅ Vérification de l'expiration
- ✅ Avertissement si expiration < 30 jours
- ✅ Vérification des permissions (Unix)

## 📊 Messages de démarrage

### Démarrage réussi (Production avec HTTPS)

```
============================================================
[WEB SERVER] Starting in PRODUCTION mode
============================================================
[OK] Certificate valid for 364 more days
[SECURITY] ✅ HTTPS Enabled
           Certificate: cert.pem
           Private Key: key.pem
[SECURITY] Production security features enabled:
           ✅ HTTPS enforced
           ✅ HSTS headers enabled
           ✅ Secure cookies enabled
           ✅ CSP headers enabled
           ✅ Rate limiting enabled
============================================================
[WEB SERVER] Starting on 0.0.0.0:5000
[WEB SERVER] Access at: https://localhost:5000
============================================================
```

### Échec (Production sans certificats)

```
============================================================
[WEB SERVER] Starting in PRODUCTION mode
============================================================
[WARNING] SSL certificates not found:
          Looking for: cert.pem and key.pem
[FATAL] Cannot start in production mode without SSL certificates

To generate self-signed certificates for testing:
  python generate_cert.py

For production, use Let's Encrypt:
  certbot certonly --standalone -d yourdomain.com
  export SSL_CERT_PATH=/etc/letsencrypt/live/yourdomain.com/fullchain.pem
  export SSL_KEY_PATH=/etc/letsencrypt/live/yourdomain.com/privkey.pem
```

## 🔧 Dépannage

### Problème : "Certificate expired"

**Solution :**
```bash
# Régénérer les certificats
python generate_cert.py

# Ou renouveler Let's Encrypt
certbot renew
```

### Problème : "Private key has insecure permissions"

**Solution (Linux/Mac) :**
```bash
chmod 600 key.pem
```

**Solution (Windows) :**
```powershell
# Clic droit sur key.pem → Propriétés → Sécurité
# Supprimer tous les utilisateurs sauf vous-même
```

### Problème : "Cannot start in production mode"

**Cause :** Certificats manquants ou invalides

**Solution :**
```bash
# Vérifier les certificats
python generate_cert.py --info

# Ou passer en mode développement temporairement
set ENVIRONMENT=development
```

### Problème : Avertissement navigateur avec certificat auto-signé

**Cause :** Normal pour les certificats auto-signés

**Solutions :**
1. **Développement** : Accepter le risque dans le navigateur
2. **Production** : Utiliser Let's Encrypt

## 📝 Checklist de déploiement

### Avant le déploiement

- [ ] Certificats SSL/TLS générés ou obtenus
- [ ] Variable `ENVIRONMENT=production` configurée
- [ ] Chemins `SSL_CERT_PATH` et `SSL_KEY_PATH` corrects
- [ ] Permissions de `key.pem` sécurisées (600)
- [ ] Firewall configuré (port 443 ouvert)
- [ ] Domaine pointant vers le serveur (si Let's Encrypt)

### Après le déploiement

- [ ] Tester l'accès HTTPS : `https://votredomaine.com:5000`
- [ ] Vérifier les headers de sécurité (F12 → Network)
- [ ] Tester la redirection HTTP → HTTPS
- [ ] Vérifier les cookies (Secure, HttpOnly, SameSite)
- [ ] Scanner avec SSL Labs : https://www.ssllabs.com/ssltest/
- [ ] Configurer le renouvellement automatique (Let's Encrypt)
- [ ] Configurer les alertes d'expiration de certificat

## 🎯 Recommandations

### Développement

1. ✅ Utiliser `ENVIRONMENT=development`
2. ✅ Générer des certificats auto-signés avec `generate_cert.py`
3. ✅ Accepter les avertissements navigateur
4. ❌ Ne JAMAIS utiliser HTTP en production

### Production

1. ✅ Utiliser `ENVIRONMENT=production`
2. ✅ Utiliser Let's Encrypt pour les certificats
3. ✅ Configurer le renouvellement automatique
4. ✅ Monitorer l'expiration des certificats
5. ✅ Utiliser un reverse proxy (nginx, Apache) pour la terminaison SSL
6. ✅ Activer HTTP/2
7. ✅ Configurer un firewall

### Sécurité maximale

1. ✅ Utiliser TLS 1.3 uniquement
2. ✅ Désactiver les ciphers faibles
3. ✅ Activer OCSP Stapling
4. ✅ Utiliser des certificats avec ECC (au lieu de RSA)
5. ✅ Implémenter Certificate Pinning (avancé)
6. ✅ Monitorer les logs SSL/TLS
7. ✅ Scanner régulièrement avec SSL Labs

## 🔗 Ressources

- **Let's Encrypt** : https://letsencrypt.org/
- **Certbot** : https://certbot.eff.org/
- **SSL Labs Test** : https://www.ssllabs.com/ssltest/
- **Mozilla SSL Config** : https://ssl-config.mozilla.org/
- **HSTS Preload** : https://hstspreload.org/

---

**💡 Conseil final :** En production, utilisez **TOUJOURS** HTTPS avec des certificats valides. La sécurité de votre bot de trading en dépend !
