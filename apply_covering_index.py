"""
Apply covering index to existing database
"""
import sys
sys.path.insert(0, 'src')
from database import Database

print("Applying covering index to funding_rates table...")
db = Database('database/trading_bot.db')

# The index will be created automatically by _apply_indexes() during initialization
# Let's verify it exists
cursor = db.conn.execute("SELECT name FROM sqlite_master WHERE type='index' AND tbl_name='funding_rates'")
indexes = [row[0] for row in cursor.fetchall()]

print(f"\nIndexes on funding_rates table:")
for idx in indexes:
    print(f"  - {idx}")

if 'idx_fr_covering' in indexes:
    print("\n[OK] Covering index successfully created!")
else:
    print("\n[WARNING] Covering index not found, creating manually...")
    db.conn.execute("""
        CREATE INDEX IF NOT EXISTS idx_fr_covering 
        ON funding_rates(pair, timestamp DESC, id, funding_rate, mark_price)
    """)
    print("[OK] Covering index created!")

db.close()
print("\nDone!")
