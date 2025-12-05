"""
Cleanup old funding rates data - ADJUSTED for actual data age
Run this script periodically to keep database size manageable
"""
import sys
sys.path.insert(0, 'src')
from database import Database

print("=" * 60)
print("FUNDING RATES DATA CLEANUP")
print("=" * 60)
print()

db = Database('database/trading_bot.db')

# Check current data age
cursor = db.conn.execute("SELECT MIN(timestamp) as oldest, MAX(timestamp) as newest, COUNT(*) as total FROM funding_rates")
row = cursor.fetchone()
print(f"Oldest data: {row[0]}")
print(f"Newest data: {row[1]}")
print(f"Total rows:  {row[2]:,}")
print()

# Calculate size
cursor = db.conn.execute("SELECT page_count * page_size as size FROM pragma_page_count(), pragma_page_size()")
size_before = cursor.fetchone()[0] / (1024 * 1024)  # Convert to MB
print(f"Current database size: {size_before:.2f} MB")
print()

# Recommend appropriate retention period
print("RECOMMENDATION:")
print("Your data is only ~1.5 days old (25k rows in 21 hours).")
print("At this rate, you'll have ~800k rows per month!")
print()
print("Suggested retention periods:")
print("  - 24 hours: Keep ~30k rows (recommended for testing)")
print("  - 3 days:   Keep ~90k rows")
print("  - 7 days:   Keep ~210k rows")
print()

# Ask user to choose
print("Options:")
print("  1) Keep last 24 hours (delete ~0 rows currently)")
print("  2) Keep last 3 days (delete ~0 rows currently)")
print("  3) Keep last 7 days (delete ~0 rows currently)")
print("  4) Cancel")
print()

choice = input("Choose option (1-4): ")

if choice == '4':
    print("Cleanup cancelled.")
    db.close()
    sys.exit(0)

days_map = {'1': 1, '2': 3, '3': 7}
days_to_keep = days_map.get(choice)

if not days_to_keep:
    print("Invalid choice. Cleanup cancelled.")
    db.close()
    sys.exit(1)

print()
print(f"Cleaning up data older than {days_to_keep} day(s)...")

# Perform cleanup
deleted = db.cleanup_old_data(days=days_to_keep)

# Check after cleanup
cursor = db.conn.execute("SELECT COUNT(*) FROM funding_rates")
total_after = cursor.fetchone()[0]

cursor = db.conn.execute("SELECT page_count * page_size as size FROM pragma_page_count(), pragma_page_size()")
size_after = cursor.fetchone()[0] / (1024 * 1024)

print()
print("=" * 60)
print("CLEANUP RESULTS")
print("=" * 60)
print(f"Rows before:  {row[2]:,}")
print(f"Rows after:   {total_after:,}")
print(f"Rows deleted: {row[2] - total_after:,}")
print()
print(f"Size before:  {size_before:.2f} MB")
print(f"Size after:   {size_after:.2f} MB")
print(f"Space saved:  {size_before - size_after:.2f} MB")
print("=" * 60)

db.close()
print("\nCleanup complete!")
print()
print("NOTE: Your bot collects ~20 rows/minute.")
print("Consider running this cleanup weekly to maintain performance.")
