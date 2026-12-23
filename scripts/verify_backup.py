"""Check a MedStock SQLite backup. Usage: python scripts/verify_backup.py <file>"""
import sqlite3
import sys
from pathlib import Path


def main(argv):
    if len(argv) != 2 or not Path(argv[1]).is_file():
        print("FAIL: give the path of an existing backup file")
        return 1
    try:
        db = sqlite3.connect(Path(argv[1]).resolve().as_uri() + "?mode=ro", uri=True)
        try:
            one = lambda sql: db.execute(sql).fetchone()[0]
            integrity = one("PRAGMA integrity_check")
            for label, table in [("Products", "product"), ("Batches", "batch"), ("Movements", "stockmovement")]:
                print(f"{label}: {one(f'SELECT COUNT(*) FROM inventory_{table}')}")
            zero = one("SELECT COUNT(*) FROM inventory_stockmovement WHERE quantity = 0")
            negative = one("SELECT COUNT(*) FROM (SELECT 1 FROM inventory_stockmovement "
                           "GROUP BY batch_id HAVING SUM(quantity) < 0)")
        finally:
            db.close()
    except sqlite3.Error as exc:
        print(f"FAIL: {exc}")
        return 1
    if integrity != "ok" or zero or negative:
        print(f"FAIL: integrity={integrity}, zero movements={zero}, negative batches={negative}")
        return 1
    print("OK")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
