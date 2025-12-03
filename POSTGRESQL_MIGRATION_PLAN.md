# Migration SQLite → PostgreSQL - Plan de Sécurité

## 🎯 Pourquoi migrer vers PostgreSQL ?

### Avantages
- ✅ **Performance** : Meilleure pour les gros volumes de données
- ✅ **Concurrence** : Gestion supérieure des accès simultanés
- ✅ **Scalabilité** : Support de millions de lignes sans ralentissement
- ✅ **Fonctionnalités avancées** : JSON, full-text search, partitioning
- ✅ **Production-ready** : Utilisé par les plus grandes entreprises

### Inconvénients
- ❌ **Complexité** : Nécessite un serveur PostgreSQL
- ❌ **Setup** : Plus difficile à configurer qu'SQLite
- ❌ **Ressources** : Consomme plus de mémoire

## 🔒 Sécurité : Requêtes Paramétrées

### ✅ SQLite (actuel) - DÉJÀ SÉCURISÉ
```python
# Placeholder: ?
cursor.execute('SELECT * FROM trades WHERE pair = ?', (pair,))
```

### ✅ PostgreSQL (futur) - CHANGEMENT MINIMAL
```python
# Placeholder: %s (au lieu de ?)
cursor.execute('SELECT * FROM trades WHERE pair = %s', (pair,))
```

> **IMPORTANT** : Les deux utilisent des requêtes paramétrées. Pas besoin de sanitization manuelle !

## 📝 Changements nécessaires

### 1. Remplacer les placeholders `?` par `%s`

**Avant (SQLite):**
```python
cursor.execute('''
    INSERT INTO trades (pair, side, entry_price, size, funding_rate)
    VALUES (?, ?, ?, ?, ?)
''', (pair, side, entry_price, size, funding_rate))
```

**Après (PostgreSQL):**
```python
cursor.execute('''
    INSERT INTO trades (pair, side, entry_price, size, funding_rate)
    VALUES (%s, %s, %s, %s, %s)
''', (pair, side, entry_price, size, funding_rate))
```

### 2. Gérer les types de données

**SQLite** : Très permissif (tout est TEXT ou NUMERIC)
**PostgreSQL** : Types stricts (INTEGER, REAL, TIMESTAMP, etc.)

```python
# PostgreSQL nécessite des types explicites
CREATE TABLE trades (
    id SERIAL PRIMARY KEY,  -- Au lieu de INTEGER PRIMARY KEY AUTOINCREMENT
    timestamp TIMESTAMPTZ DEFAULT NOW(),  -- Au lieu de DATETIME
    pair VARCHAR(20) NOT NULL,  -- Au lieu de TEXT
    entry_price DECIMAL(18, 8) NOT NULL,  -- Au lieu de REAL
    ...
)
```

### 3. Gestion des connexions

**SQLite (actuel):**
```python
self.conn = sqlite3.connect(db_path, check_same_thread=False)
```

**PostgreSQL (futur):**
```python
import psycopg2
from psycopg2 import pool

# Connection pooling pour la performance
self.pool = psycopg2.pool.SimpleConnectionPool(
    minconn=1,
    maxconn=10,
    host='localhost',
    database='trading_bot',
    user='bot_user',
    password=os.getenv('DB_PASSWORD')  # JAMAIS en dur !
)
```

### 4. Transactions

**SQLite:**
```python
self.conn.execute('BEGIN')
# ...
self.conn.execute('COMMIT')
```

**PostgreSQL:**
```python
conn.autocommit = False  # Par défaut
# Les transactions sont automatiques
conn.commit()
```

## 🛡️ Sécurité supplémentaire pour PostgreSQL

### 1. Variables d'environnement pour les credentials

```python
# ❌ MAUVAIS
conn = psycopg2.connect(
    host='localhost',
    user='admin',
    password='password123'  # DANGER !
)

# ✅ BON
conn = psycopg2.connect(
    host=os.getenv('DB_HOST'),
    user=os.getenv('DB_USER'),
    password=os.getenv('DB_PASSWORD')
)
```

### 2. Validation des types d'entrée

```python
def insert_trade(self, pair: str, side: str, entry_price: float, ...):
    # Validation basique
    if not isinstance(pair, str) or len(pair) > 20:
        raise ValueError("Invalid pair format")
    
    if side not in ['LONG', 'SHORT']:
        raise ValueError("Side must be LONG or SHORT")
    
    if not isinstance(entry_price, (int, float)) or entry_price <= 0:
        raise ValueError("Entry price must be positive number")
    
    # Ensuite, requête paramétrée (déjà sécurisée)
    cursor.execute('''
        INSERT INTO trades (pair, side, entry_price, ...)
        VALUES (%s, %s, %s, ...)
    ''', (pair, side, entry_price, ...))
```

### 3. Limiter les permissions de la base de données

```sql
-- Créer un utilisateur avec permissions limitées
CREATE USER bot_user WITH PASSWORD 'secure_password';

-- Donner uniquement les permissions nécessaires
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO bot_user;

-- NE PAS donner DROP, CREATE TABLE, etc.
```

## 🚀 Recommandations

### Pour l'instant (SQLite)
1. ✅ **Gardez le code actuel** - Il est déjà sécurisé
2. ✅ **Ajoutez validation des types** (optionnel mais recommandé)
3. ❌ **N'ajoutez PAS de sanitization manuelle** - Redondant et dangereux

### Pour migration future (PostgreSQL)
1. 🔄 **Remplacer `?` par `%s`** dans toutes les requêtes
2. 🔄 **Adapter les types SQL** (SERIAL, TIMESTAMPTZ, DECIMAL, etc.)
3. 🔄 **Utiliser connection pooling** pour la performance
4. 🔒 **Stocker credentials dans variables d'environnement**
5. 🔒 **Créer utilisateur DB avec permissions limitées**

## 📦 Dépendances à ajouter

```bash
# Pour PostgreSQL
pip install psycopg2-binary

# Ou la version compilée (plus rapide)
pip install psycopg2
```

## 🎯 Conclusion

**Pour votre question initiale :**

> "Ajouter input sanitization partout est une bonne idée ?"

**Réponse : NON pour SQLite actuel, PARTIELLEMENT pour PostgreSQL futur**

- ❌ **Sanitization manuelle** : Non, les requêtes paramétrées suffisent
- ✅ **Validation des types** : Oui, c'est une bonne pratique
- ✅ **Variables d'environnement** : Oui, pour PostgreSQL
- ✅ **Permissions DB limitées** : Oui, pour PostgreSQL

**Votre code actuel est déjà bien sécurisé !** 🎉

La migration vers PostgreSQL nécessitera des changements, mais la sécurité de base (requêtes paramétrées) restera la même.
