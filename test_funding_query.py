import sys
sys.path.insert(0, 'src')
from database import Database
import time

db = Database('database/trading_bot.db')

print("Testing get_latest_funding_rates performance...")
start = time.time()
result = db.get_latest_funding_rates()
elapsed = time.time() - start

print(f"Query took: {elapsed:.3f}s")
print(f"Results: {len(result)} pairs")
if result:
    print(f"Sample: {result[0]}")

# Check total rows in funding_rates table
cursor = db.conn.execute("SELECT COUNT(*) FROM funding_rates")
total_rows = cursor.fetchone()[0]
print(f"Total funding_rates rows: {total_rows}")

db.close()
