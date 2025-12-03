import sqlite3
import os
from datetime import datetime, timedelta
from src.database import Database

DB_PATH = 'database/trading.db'

def test_cleanup():
    db = Database(DB_PATH)
    
    # Insert old data (60 days ago)
    old_date = datetime.now() - timedelta(days=60)
    old_ts = old_date.strftime('%Y-%m-%d %H:%M:%S')
    
    with db.get_connection() as conn:
        conn.execute('''
            INSERT INTO funding_rates (pair, funding_rate, timestamp)
            VALUES ('TEST-OLD', 0.001, ?)
        ''', (old_ts,))
        
        conn.execute('''
            INSERT INTO performance_metrics (total_capital, available_capital, timestamp)
            VALUES (1000, 1000, ?)
        ''', (old_ts,))
        
    print("Inserted old test data.")
    
    # Run cleanup (keep 30 days)
    deleted = db.cleanup_old_data(days=30)
    print(f"Cleanup deleted {deleted} rows.")
    
    # Verify
    with db.get_connection() as conn:
        cursor = conn.execute("SELECT count(*) FROM funding_rates WHERE pair = 'TEST-OLD'")
        count = cursor.fetchone()[0]
        
        if count == 0 and deleted >= 2:
            print("[SUCCESS] Old data cleaned up.")
        else:
            print(f"[FAIL] Old data still exists or count mismatch. Count: {count}, Deleted: {deleted}")

if __name__ == "__main__":
    test_cleanup()
