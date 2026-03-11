# 🥤 Vending Machine — Python-SQLite Application 🍫

A console-based vending machine simulator with a **password-encrypted admin panel** and a **customer-friendly purchasing interface**, built on a **Python-SQLite** backend.

---

## Features

### Admin Panel (password-protected)
| Feature | Description |
|---------|-------------|
| Add Item | Add new items with name, category, price and quantity |
| Remove Item | Remove items by ID |
| Refill Item | Increase stock quantity of existing items |
| Input Repair Detail | Log repair/maintenance records |
| Check Repair Details | View all repair records |
| Change Password | Update admin credentials |

### Customer Zone
| Feature | Description |
|---------|-------------|
| View Menu | Browse all in-stock items |
| Purchase | Select items, specify quantity, get itemised bill |

---

## Prerequisites

- **Python 3.6+**
- (No external database required — uses built-in SQLite)

## Setup

### 1. Run the database setup (Optional)
```bash
python db_setup.py
```
This creates the `vending_machine.db` file, tables, a default admin account, and sample items. If the file already exists, it will skip existing data.

**Default Admin Credentials:**
- Username: `admin`
- Password: `admin123`

## 🖥️ Modern Python GUI (Recommended)

To launch the premium desktop application (supports Admin Add/Edit/Remove and Customer Zone):

```bash
python vending_machine_gui.py
```

### Features:
- **Customer Zone**: Interactive item grid and billing.
- **Admin Panel**: Full inventory control (Add/Edit/Delete) and Repair Logs.

## 💻 CLI Application (Legacy)

To run the original command-line interface:

```bash
python vending_machine.py
```
Follow the on-screen prompts to choose Admin or Customer mode.

---

## File Structure

```
python project/
├── app.py                # Flask Web Server
├── db_manager.py         # Shared Database Logic
├── db_setup.py           # One-time database setup
├── vending_machine.py    # Main CLI application
├── vending_machine.db    # SQLite database file
├── templates/            # HTML templates
└── static/               # CSS and JS assets
```

---

## Database Schema

```
vending_machine.db
├── admin    (id, username, password)
├── items    (item_id, name, category, price, quantity)
└── repairs  (repair_id, item_id FK, description, date_reported, status)
```
