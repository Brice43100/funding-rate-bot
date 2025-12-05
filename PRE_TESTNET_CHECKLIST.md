# 🚀 Checklist Pré-Testnet Hyperliquid

**Date :** 2025-12-03  
**Objectif :** Préparer le bot pour un déploiement testnet sécurisé et fonctionnel

---

## 🔴 CRITIQUE (À faire AVANT testnet)

### 1. **Problème Async/Sync URGENT** ⚠️
- [ ] **Implémenter aiosqlite** (voir `ASYNC_SYNC_ANALYSIS.md`)
  - Impact : 6x plus rapide, event loop non bloqué
  - Temps : 2-3 heures
  - Fichier : `src/async_database.py` existe déjà mais pas utilisé partout
  - **Action :** Migrer tous les appels DB vers async

### 2. **Credentials & Sécurité** 🔒
- [ ] **Générer certificats SSL** pour HTTPS
  ```bash
  python generate_cert.py
  ```
- [ ] **Configurer .env** avec vraies credentials testnet
  - `HYPERLIQUID_PRIVATE_KEY` (testnet)
  - `HYPERLIQUID_WALLET_ADDRESS` (testnet)
  - `JWT_SECRET_KEY` (générer avec `os.urandom(32).hex()`)
  - `ENVIRONMENT=production`
- [ ] **Vérifier permissions** `key.pem` (chmod 600 sur Linux)
- [ ] **Ne JAMAIS commit** `.env` ou `key.pem`

### 3. **Configuration Testnet** ⚙️
- [ ] **Vérifier config.py**
  - `HYPERLIQUID_TESTNET = True`
  - `SIMULATION_MODE = False` (pour vrai testnet)
  - `INITIAL_CAPITAL` = montant testnet réel
- [ ] **Funding testnet** : Obtenir des tokens testnet
  - Hyperliquid testnet faucet
  - Vérifier balance avant de lancer

### 4. **Tests de Connexion** 🔌
- [ ] **Tester connexion API**
  ```bash
  python tests/test_connection.py
  ```
- [ ] **Vérifier WebSocket** fonctionne
- [ ] **Tester get_funding_rates()** retourne des données
- [ ] **Tester get_user_state()** avec wallet testnet

### 5. **Gestion d'Erreurs** 🛡️
- [ ] **Ajouter try/catch** dans `arbitrage_engine.py`
  - Autour des appels API
  - Autour des placements d'ordres
  - Autour des écritures DB
- [ ] **Implémenter retry logic** pour API calls
  - Exponential backoff
  - Max retries (3-5)
- [ ] **Emergency stop** fonctionnel
  - Tester `risk_manager.activate_emergency_stop()`

---

## 🟠 IMPORTANT (Recommandé avant testnet)

### 6. **Monitoring & Alertes** 📊
- [ ] **Telegram notifications** fonctionnelles
  - Tester `telegram_notifier.py`
  - Configurer `TELEGRAM_BOT_TOKEN` et `TELEGRAM_CHAT_ID`
- [ ] **Logs structurés**
  - Vérifier `logger.py` log dans fichier
  - Rotation des logs configurée
- [ ] **Dashboard web** accessible
  - Tester `http://localhost:5000` (ou HTTPS)
  - Vérifier JWT authentication

### 7. **Limites & Protections** 🎯
- [ ] **Vérifier risk_manager.py**
  - `MAX_POSITION_SIZE` approprié pour testnet
  - `STOP_LOSS_THRESHOLD` configuré
  - `MAX_EXPOSURE_PCT` = 50% ou moins
- [ ] **Rate limiting** API Hyperliquid
  - Vérifier limites dans docs Hyperliquid
  - Implémenter throttling si nécessaire
- [ ] **Position limits** testnet
  - Vérifier limites de taille de position
  - Tester avec petites positions d'abord

### 8. **Dry Run / Simulation** 🧪
- [ ] **Tester en SIMULATION_MODE** d'abord
  ```python
  SIMULATION_MODE = True
  HYPERLIQUID_TESTNET = True
  ```
- [ ] **Vérifier logique de trading**
  - Détection d'opportunités
  - Calcul de taille de position
  - Logique de fermeture
- [ ] **Tester pendant 24h** en simulation
  - Vérifier stabilité
  - Pas de memory leaks
  - Pas de crashes

### 9. **Database & Backup** 💾
- [ ] **Tester backup automatique**
  - Vérifier `db.backup()` fonctionne
  - Configurer backup périodique
- [ ] **Migration schema** si nécessaire
  - Vérifier `db_version` table
  - Tester migrations
- [ ] **Cleanup automatique** des vieilles données
  - Configurer `cleanup_old_data()`

---

## 🟡 SOUHAITABLE (Améliore l'expérience)

### 10. **Performance** ⚡
- [ ] **Implémenter connection pooling**
  - Pour database (si PostgreSQL)
  - Pour HTTP client
- [ ] **Optimiser requêtes DB**
  - Indexes sur colonnes fréquentes
  - Batch inserts si possible
- [ ] **Caching** des données statiques
  - Funding rates (cache 1-5 min)
  - Prix (cache 10-30 sec)

### 11. **Documentation** 📖
- [ ] **README.md** à jour
  - Instructions de déploiement
  - Configuration testnet
  - Troubleshooting
- [ ] **API documentation**
  - Endpoints web server
  - Paramètres de configuration
- [ ] **Runbook** pour incidents
  - Que faire si le bot crash
  - Comment redémarrer
  - Comment vérifier les logs

### 12. **Tests Additionnels** 🧪
- [ ] **Tests d'intégration** avec API réelle
  - Tester placement d'ordre (testnet)
  - Tester annulation d'ordre
  - Tester fermeture de position
- [ ] **Load testing**
  - Tester avec 10+ paires simultanées
  - Vérifier performance sous charge
- [ ] **Chaos testing**
  - Simuler perte de connexion
  - Simuler erreurs API
  - Vérifier recovery

### 13. **Observabilité** 👁️
- [ ] **Métriques** exportées
  - Prometheus metrics (optionnel)
  - Nombre d'opportunités trouvées
  - Nombre de trades exécutés
  - P&L en temps réel
- [ ] **Healthcheck endpoint** robuste
  - `/api/health` retourne état détaillé
  - Vérifier tous les composants
- [ ] **Alerting** configuré
  - Email/Telegram sur erreurs
  - Alerte si bot s'arrête
  - Alerte si P&L < seuil

---

## 📋 Checklist de Déploiement

### Avant de lancer sur testnet :

1. ✅ **Tous les tests passent** (20/20) ✅ FAIT
2. ✅ **Sécurité validée** (input validation, HTTPS) ✅ FAIT
3. ⚠️ **Async/Sync résolu** (aiosqlite implémenté) ❌ À FAIRE
4. ⚠️ **Credentials configurées** (.env testnet) ❌ À FAIRE
5. ⚠️ **Connexion testnet testée** ❌ À FAIRE
6. ⚠️ **Simulation 24h réussie** ❌ À FAIRE
7. ⚠️ **Monitoring actif** (Telegram, logs) ❌ À FAIRE
8. ⚠️ **Emergency stop testé** ❌ À FAIRE

### Premier lancement testnet :

1. **Commencer PETIT**
   - Capital : $10-50 testnet
   - 1-2 paires seulement
   - Leverage 1-2x max
   - Surveiller activement

2. **Surveiller pendant 1h**
   - Vérifier logs en temps réel
   - Vérifier dashboard
   - Vérifier positions sur Hyperliquid
   - Prêt à arrêter immédiatement

3. **Si stable, augmenter progressivement**
   - Ajouter plus de paires
   - Augmenter capital
   - Augmenter leverage (prudemment)

---

## 🎯 Priorités Recommandées

### Phase 1 : CRITIQUE (1-2 jours)
1. ✅ Migrer vers aiosqlite (2-3h)
2. ✅ Configurer credentials testnet (30min)
3. ✅ Tester connexion API (1h)
4. ✅ Implémenter retry logic (1-2h)
5. ✅ Tester emergency stop (30min)

### Phase 2 : IMPORTANT (1 jour)
6. ✅ Configurer Telegram (1h)
7. ✅ Simulation 24h (24h + monitoring)
8. ✅ Vérifier risk limits (1h)
9. ✅ Tester backup DB (30min)

### Phase 3 : SOUHAITABLE (optionnel)
10. ✅ Documentation (2-3h)
11. ✅ Tests d'intégration (2-3h)
12. ✅ Métriques & observabilité (3-4h)

---

## 🚨 Red Flags - NE PAS lancer si :

- ❌ Tests ne passent pas tous
- ❌ Async/Sync pas résolu (event loop bloqué)
- ❌ Pas de HTTPS en production
- ❌ Credentials en clair dans le code
- ❌ Pas de emergency stop
- ❌ Pas de monitoring (logs, alertes)
- ❌ Simulation pas testée
- ❌ Connexion API pas vérifiée

---

## ✅ Green Lights - Prêt si :

- ✅ Tous les tests passent (20/20)
- ✅ Async/Sync résolu (aiosqlite)
- ✅ HTTPS configuré
- ✅ Credentials sécurisées (.env)
- ✅ Emergency stop testé
- ✅ Monitoring actif (Telegram + logs)
- ✅ Simulation 24h stable
- ✅ Connexion testnet validée
- ✅ Commencer avec $10-50 et 1-2 paires

---

**Temps estimé total : 3-5 jours de préparation**

**Recommandation :** Ne pas se précipiter. Mieux vaut 1 semaine de préparation que perdre des fonds (même testnet) à cause d'un bug.
