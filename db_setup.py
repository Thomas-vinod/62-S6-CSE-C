# ============================================================
#  VENDING MACHINE — DATABASE SETUP (SQLite)
#  Run this script ONCE to create the database and tables.
#  No MySQL needed — uses built-in SQLite!
# ============================================================

import sqlite3
import hashlib
import os


DB_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "vending_machine.db")


def hash_password(password: str) -> str:
    """Return SHA-256 hex digest of the given password."""
    return hashlib.sha256(password.encode()).hexdigest()


def main():
    print("=" * 55)
    print("   VENDING MACHINE — DATABASE SETUP")
    print("=" * 55)

    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    print(f"\n[✓] Database file: {DB_FILE}")

    # --- Create 'admin' table ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS admin (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            username    TEXT NOT NULL UNIQUE,
            password    TEXT NOT NULL
        )
    """)
    print("[✓] Table 'admin' created.")

    # --- Create 'items' table ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS items (
            item_id     INTEGER PRIMARY KEY AUTOINCREMENT,
            name        TEXT NOT NULL,
            category    TEXT NOT NULL,
            price       REAL NOT NULL,
            quantity    INTEGER NOT NULL DEFAULT 0
        )
    """)
    print("[✓] Table 'items' created.")

    # --- Create 'repairs' table ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS repairs (
            repair_id       INTEGER PRIMARY KEY AUTOINCREMENT,
            item_id         INTEGER,
            description     TEXT NOT NULL,
            date_reported   TEXT NOT NULL,
            status          TEXT DEFAULT 'Pending',
            FOREIGN KEY (item_id) REFERENCES items(item_id)
                ON DELETE SET NULL
        )
    """)
    print("[✓] Table 'repairs' created.")

    # --- Create 'admin_logins' table ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS admin_logins (
            login_id        INTEGER PRIMARY KEY AUTOINCREMENT,
            username        TEXT NOT NULL,
            login_date      TEXT NOT NULL,
            login_time      TEXT NOT NULL
        )
    """)
    print("[✓] Table 'admin_logins' created.")

    # --- Insert default admin (skip if already exists) ---
    cursor.execute("SELECT COUNT(*) FROM admin WHERE username = 'admin'")
    if cursor.fetchone()[0] == 0:
        hashed = hash_password("admin123")
        cursor.execute(
            "INSERT INTO admin (username, password) VALUES (?, ?)",
            ("admin", hashed),
        )
        print("[✓] Default admin account created  (username: admin / password: admin123)")
    else:
        print("[i] Default admin account already exists — skipped.")

    # --- Insert some sample items ---
    cursor.execute("SELECT COUNT(*) FROM items")
    if cursor.fetchone()[0] == 0:
        sample_items = [
            ("Coca-Cola",       "Drinks",   35.00, 10),
            ("Pepsi",           "Drinks",   35.00, 10),
            ("Mineral Water",   "Drinks",   20.00, 15),
            ("Lays Chips",      "Snacks",   20.00, 12),
            ("KitKat",          "Sweets",   30.00,  8),
            ("Dairy Milk",      "Sweets",   40.00, 10),
            ("Oreo Biscuits",   "Snacks",   25.00, 10),
            ("Mango Juice",     "Drinks",   30.00,  8),
            ("Kurkure",         "Snacks",   10.00, 15),
            ("5 Star",          "Sweets",   20.00, 12),
        ]
        cursor.executemany(
            "INSERT INTO items (name, category, price, quantity) VALUES (?, ?, ?, ?)",
            sample_items,
        )
        print(f"[✓] {len(sample_items)} sample items inserted.")
    else:
        print("[i] Items table already has data — skipped sample insert.")

    conn.commit()
    conn.close()
    print("\n✅  Database setup complete!\n")


if __name__ == "__main__":
    main()
