import sqlite3
import os

DB_PATH = 'database/trading.db'

def verify_indexes():
    if not os.path.exists(DB_PATH):
        print(f"[ERROR] Database not found at {DB_PATH}")
        return

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.execute("SELECT name FROM sqlite_master WHERE type='index'")
    indexes = [row[0] for row in cursor.fetchall()]
    conn.close()

    expected_indexes = [
        'idx_fr_pair_time',
        'idx_trades_status',
        'idx_metrics_time',
        'idx_positions_pair'
    ]

    print("\nChecking Indexes:")
    all_ok = True
    for idx in expected_indexes:
        if idx in indexes:
            print(f"[OK] Found index: {idx}")
        else:
            print(f"[FAIL] Missing index: {idx}")
            all_ok = False
    
    if all_ok:
        print("\n[SUCCESS] All indexes verified.")
    else:
        print("\n[FAILURE] Some indexes are missing.")

if __name__ == "__main__":
    verify_indexes()
