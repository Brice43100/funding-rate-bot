# 🚀 Prochaines Étapes Critiques pour Testnet

## ✅ Ce qui est déjà fait
- ✅ Tests: 20/20 passent (100%)
- ✅ Sécurité: Input validation implémentée
- ✅ HTTPS: Support complet
- ✅ Async: aiosqlite implémenté

## 🔴 PRIORITÉ #1 : Configuration (30-60 min)

### 1. Créer fichier `.env` 

**Créer :** `c:\Users\Marge\.gemini\antigravity\scratch\funding-rate-bot\.env`

```bash
# ==============================================
# HYPERLIQUID TESTNET CONFIGURATION
# ==============================================

# Mode
SIMULATION_MODE=true
HYPERLIQUID_TESTNET=true

# Credentials (À REMPLIR après avoir créé wallet testnet)
HYPERLIQUID_PRIVATE_KEY=your_testnet_private_key_here
HYPERLIQUID_WALLET_ADDRESS=your_testnet_wallet_address_here

# Trading Parameters
INITIAL_CAPITAL=1000
MIN_FUNDING_RATE=0.0001
MAX_POSITION_SIZE_PCT=0.30
STOP_LOSS_PCT=0.10

# Trading Pairs
TRADING_PAIRS=BTC,ETH,SOL

# Web Dashboard
FLASK_PORT=5000
FLASK_DEBUG=false

# Database
DATABASE_PATH=database/trading.db

# Logging
LOG_LEVEL=INFO

# JWT (Générer avec: python -c "import os; print(os.urandom(32).hex())")
JWT_SECRET_KEY=your_generated_jwt_secret_here

# Environment
ENVIRONMENT=development

# Telegram (OPTIONNEL pour l'instant)
TELEGRAM_ENABLED=false
TELEGRAM_BOT_TOKEN=
TELEGRAM_CHAT_ID=
```

**Actions :**
1. Créer le fichier `.env` à la racine du projet
2. Générer JWT secret : `python -c "import os; print(os.urandom(32).hex())"`
3. Pour l'instant, laisser `SIMULATION_MODE=true`

---

### 2. Générer Certificats SSL (5 min)

```bash
cd c:\Users\Marge\.gemini\antigravity\scratch\funding-rate-bot
python generate_cert.py
```

**Résultat attendu :**
- `cert.pem` créé
- `key.pem` créé
- Message de succès

---

### 3. Ajouter `.env` au `.gitignore`

**Créer/Modifier :** `.gitignore`

```
# Secrets
.env
*.pem
key.pem
cert.pem

# Database
database/
*.db

# Python
__pycache__/
*.pyc
venv/
.pytest_cache/

# Logs
logs/
*.log
```

---

## 🔴 PRIORITÉ #2 : Tests de Connexion (30 min)

### 1. Tester en mode SIMULATION d'abord

```bash
# Vérifier que .env est chargé
python -c "from src.config import config; config.display()"
```

**Attendu :** Affiche la config avec SIMULATION MODE

### 2. Tester connexion simulée

```bash
python tests/test_connection.py
```

**Attendu :** Tests passent en mode simulation

### 3. Obtenir tokens testnet (quand prêt pour vrai testnet)

**Étapes :**
1. Aller sur Hyperliquid testnet faucet
2. Créer wallet testnet
3. Obtenir tokens testnet
4. Mettre à jour `.env` avec vraies credentials
5. Passer `SIMULATION_MODE=false`

---

## 🟠 PRIORITÉ #3 : Monitoring (30 min)

### 1. Vérifier logs

```bash
# Lancer le bot
python src/main.py

# Vérifier que les logs s'affichent
# Vérifier qu'un fichier log est créé
```

### 2. Tester dashboard

```bash
# Ouvrir navigateur
https://localhost:5000

# Accepter le warning certificat auto-signé
# Vérifier que la page de login s'affiche
```

### 3. Telegram (OPTIONNEL maintenant)

**Pour plus tard :**
1. Créer bot Telegram avec @BotFather
2. Obtenir token
3. Obtenir chat_id
4. Mettre à jour `.env`
5. Passer `TELEGRAM_ENABLED=true`

---

## 🟡 PRIORITÉ #4 : Simulation 24h

### Configuration pour simulation

```bash
# .env
SIMULATION_MODE=true
HYPERLIQUID_TESTNET=true
INITIAL_CAPITAL=1000
TRADING_PAIRS=BTC,ETH
```

### Lancer simulation

```bash
python src/main.py
```

### Surveiller

- [ ] Vérifier stabilité (pas de crash)
- [ ] Vérifier logs (pas d'erreurs répétées)
- [ ] Vérifier dashboard accessible
- [ ] Vérifier détection d'opportunités
- [ ] Vérifier calculs de PnL

---

## 📋 Checklist Complète

### Avant de lancer en vrai testnet

- [ ] ✅ `.env` créé et configuré
- [ ] ✅ Certificats SSL générés
- [ ] ✅ `.gitignore` configuré
- [ ] ✅ Simulation 24h stable
- [ ] ✅ Dashboard accessible
- [ ] ✅ Logs fonctionnent
- [ ] ✅ Wallet testnet créé
- [ ] ✅ Tokens testnet obtenus
- [ ] ✅ Credentials testnet dans `.env`
- [ ] ✅ `SIMULATION_MODE=false`
- [ ] ✅ Tests connexion passent

### Premier lancement testnet

- [ ] Capital: $10-50 max
- [ ] 1-2 paires seulement
- [ ] Leverage 1-2x max
- [ ] Surveillance active 1h minimum

---

## ⏱️ Temps Estimé

| Phase | Temps | Quand |
|-------|-------|-------|
| Configuration .env | 15 min | **Maintenant** |
| Générer certificats | 5 min | **Maintenant** |
| Tests simulation | 30 min | **Maintenant** |
| Simulation 24h | 24h | Après config |
| Wallet testnet | 15 min | Quand prêt |
| Premier test | 1h | Après simulation |

**Total : ~2 jours** (dont 24h de simulation passive)

---

## 🎯 Action Immédiate

**Les 3 choses à faire MAINTENANT (30 min) :**

1. **Créer `.env`** (copier le template ci-dessus)
2. **Générer certificats** : `python generate_cert.py`
3. **Tester** : `python src/main.py`

Voulez-vous que je vous aide à créer le fichier `.env` maintenant ?
