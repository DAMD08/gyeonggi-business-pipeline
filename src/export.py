import csv 
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "data" / "stores.db"
OUT = ROOT / "data" / "export" / "stores.csv"

def main():
    if not DB.exists():
        raise SystemExit(f"Database not found: {DB}")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB) as con:
        cur = con.cursor()
        cur.execute("SELECT * FROM stores")
        rows = cur.fetchall()
        with open(OUT, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow([description[0] for description in cur.description])  # Write header
            writer.writerows(rows)
    print(f"Exported {len(rows)} rows to {OUT}")

if __name__ == "__main__":
    
        main()