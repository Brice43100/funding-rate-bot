# 🚀 Guide de Démarrage Rapide - Mode Simulation

## ✅ Vous êtes prêt à démarrer !

Le bot est configuré en **MODE SIMULATION** - aucune connexion API réelle n'est nécessaire.

### Démarrer le Bot

**Option 1 : Double-cliquez sur le fichier**
```
start_bot.bat
```

**Option 2 : Ligne de commande**
```bash
cd C:\Users\Marge\.gemini\antigravity\scratch\funding-rate-bot
start_bot.bat
```

### Accéder au Dashboard

Une fois le bot démarré, ouvrez votre navigateur :
```
http://localhost:5000
```

## 🎮 Mode Simulation

Le bot fonctionne actuellement en **MODE SIMULATION** :
- ✅ Pas besoin de credentials Hyperliquid
- ✅ Pas de connexion API réelle
- ✅ Génère des données de marché réalistes
- ✅ Simule les trades automatiquement
- ✅ Parfait pour apprendre et tester

### Ce que vous verrez :

1. **Funding Rates simulés** pour BTC, ETH, SOL
2. **Prix de marché** qui varient de manière réaliste
3. **Trades automatiques** quand les opportunités apparaissent
4. **Dashboard en temps réel** avec tous les graphiques
5. **Historique complet** des trades simulés

## 📊 Que fait le bot ?

Le bot va :
1. Surveiller les funding rates toutes les 30 secondes
2. Détecter les opportunités (funding rate > 0.01%)
3. Ouvrir des positions automatiquement
4. Suivre le P&L en temps réel
5. Fermer les positions si nécessaire

## ⚙️ Configuration

Le fichier `.env` est configuré avec :
- `SIMULATION_MODE=true` - Mode simulation activé
- `INITIAL_CAPITAL=1000` - Capital de départ $1000
- `MIN_FUNDING_RATE=0.0001` - Seuil minimum 0.01%
- `MAX_POSITION_SIZE_PCT=0.30` - Max 30% par position
- `STOP_LOSS_PCT=0.10` - Stop-loss à -10%

## 🔄 Passer en Mode Réel (Plus tard)

Quand vous serez prêt à trader avec de vrais fonds :

1. Obtenez des credentials Hyperliquid testnet
2. Éditez `.env` et changez :
   ```env
   SIMULATION_MODE=false
   HYPERLIQUID_PRIVATE_KEY=votre_clé_privée
   HYPERLIQUID_WALLET_ADDRESS=votre_adresse
   ```
3. Redémarrez le bot

## 🛑 Arrêter le Bot

Appuyez sur `Ctrl+C` dans la console ou fermez la fenêtre.

## 📝 Logs

Tous les logs s'affichent dans la console :
- 💡 Opportunités détectées
- ✅ Trades exécutés
- 💰 Positions fermées
- 📊 Résumés de portfolio

## ❓ Problèmes ?

Si le bot ne démarre pas :
1. Vérifiez que le port 5000 est libre
2. Assurez-vous que les dépendances sont installées
3. Vérifiez le fichier `.env` existe

---

**Prêt ? Lancez `start_bot.bat` et ouvrez http://localhost:5000 ! 🚀**
