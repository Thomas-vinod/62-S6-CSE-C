# ============================================================
#  VENDING MACHINE — DATABASE MANAGER
#  Centralized data access layer for CLI and Web versions.
# ============================================================

import sqlite3
import hashlib
import os
import datetime

DB_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "vending_machine.db")

def get_connection():
    """Return a SQLite connection with foreign keys enabled."""
    conn = sqlite3.connect(DB_FILE)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def hash_password(password: str) -> str:
    """Return SHA-256 hex digest of the given password."""
    return hashlib.sha256(password.encode()).hexdigest()

# --- Item Management ---

def get_all_items(only_available=False):
    """Fetch items from the database."""
    conn = get_connection()
    cursor = conn.cursor()
    query = "SELECT item_id, name, category, price, quantity FROM items"
    if only_available:
        query += " WHERE quantity > 0 ORDER BY category, name"
    else:
        query += " ORDER BY item_id"
    cursor.execute(query)
    rows = cursor.fetchall()
    conn.close()
    return rows

def get_item_by_id(item_id):
    """Fetch a single item by ID."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT name, category, price, quantity FROM items WHERE item_id = ?", (item_id,))
    row = cursor.fetchone()
    conn.close()
    return row

def add_item(name, category, price, quantity):
    """Add a new item and return its ID."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO items (name, category, price, quantity) VALUES (?, ?, ?, ?)",
        (name, category, price, quantity),
    )
    conn.commit()
    item_id = cursor.lastrowid
    conn.close()
    return item_id

def remove_item(item_id):
    """Delete an item by ID."""
    conn = get_connection()
    cursor = conn.cursor()
    # Also delete associated repairs to maintain integrity
    cursor.execute("DELETE FROM repairs WHERE item_id = ?", (item_id,))
    cursor.execute("DELETE FROM items WHERE item_id = ?", (item_id,))
    conn.commit()
    conn.close()

def update_item_details(item_id, name, category, price, quantity):
    """Update all details of an existing item."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE items SET name = ?, category = ?, price = ?, quantity = ? WHERE item_id = ?",
        (name, category, price, quantity, item_id)
    )
    conn.commit()
    conn.close()

def update_quantity(item_id, delta):
    """Update item quantity by adding delta (can be negative)."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE items SET quantity = quantity + ? WHERE item_id = ?", (delta, item_id))
    conn.commit()
    conn.close()

# --- Admin & Auth ---

def authenticate_admin(username, password):
    """Verify admin credentials."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT password FROM admin WHERE username = ?", (username,))
    result = cursor.fetchone()
    conn.close()
    if result and result[0] == hash_password(password):
        return True
    return False

def change_admin_password(username, old_password, new_password):
    """Change admin password after verification."""
    if authenticate_admin(username, old_password):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE admin SET password = ? WHERE username = ?",
            (hash_password(new_password), username),
        )
        conn.commit()
        conn.close()
        return True
    return False

# --- Admin Audit Logs ---

def log_admin_login(username):
    """Record a successful admin login with date and time."""
    now = datetime.datetime.now()
    date_str = now.strftime("%Y-%m-%d")
    time_str = now.strftime("%H:%M:%S")
    
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO admin_logins (username, login_date, login_time) VALUES (?, ?, ?)",
        (username, date_str, time_str)
    )
    conn.commit()
    conn.close()

def get_admin_login_logs():
    """Fetch all admin login records."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT username, login_date, login_time FROM admin_logins ORDER BY login_id DESC")
    rows = cursor.fetchall()
    conn.close()
    return rows

# --- Repairs ---

def log_repair(item_id, description, date_str=None):
    """Log a repair event."""
    if not date_str:
        date_str = datetime.date.today().isoformat()
    
    conn = get_connection()
    cursor = conn.cursor()
    if item_id == 0 or item_id is None:
        cursor.execute(
            "INSERT INTO repairs (item_id, description, date_reported) VALUES (NULL, ?, ?)",
            (description, date_str),
        )
    else:
        cursor.execute(
            "INSERT INTO repairs (item_id, description, date_reported) VALUES (?, ?, ?)",
            (item_id, description, date_str),
        )
    conn.commit()
    conn.close()

def get_repairs():
    """Fetch all repair records."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT r.repair_id, IFNULL(i.name, 'General'), r.description,
               r.date_reported, r.status
        FROM repairs r
        LEFT JOIN items i ON r.item_id = i.item_id
        ORDER BY r.date_reported DESC
    """)
    rows = cursor.fetchall()
    conn.close()
    return rows
