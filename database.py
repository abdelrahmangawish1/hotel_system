import sqlite3
from config import DB_PATH


def get_connection():
  conn = sqlite3.connect(DB_PATH)
  conn.row_factory = sqlite3.Row
  conn.execute("PRAGMA foreign_keys = ON;")
  return conn


def init_db():
  conn = get_connection()
  cursor = conn.cursor()

  # Rooms Table with cleaning_status included
  cursor.execute("""
        CREATE TABLE IF NOT EXISTS rooms (
            room_number TEXT PRIMARY KEY,
            room_type TEXT NOT NULL,
            price_per_night REAL NOT NULL,
            status TEXT DEFAULT 'Available',
            cleaning_status TEXT DEFAULT 'Clean'
        )
    """)

  # Guests Table
  cursor.execute("""
        CREATE TABLE IF NOT EXISTS guests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            phone TEXT NOT NULL,
            email TEXT NOT NULL
        )
    """)

  # Reservations Table
  cursor.execute("""
        CREATE TABLE IF NOT EXISTS reservations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            guest_id INTEGER,
            room_number TEXT,
            check_in_date TEXT NOT NULL,
            check_out_date TEXT NOT NULL,
            status TEXT DEFAULT 'Confirmed',
            FOREIGN KEY(guest_id) REFERENCES guests(id),
            FOREIGN KEY(room_number) REFERENCES rooms(room_number)
        )
    """)

  # Billing Table
  cursor.execute("""
        CREATE TABLE IF NOT EXISTS billing (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            reservation_id INTEGER,
            subtotal REAL NOT NULL,
            tax REAL NOT NULL,
            total_amount REAL NOT NULL,
            payment_status TEXT DEFAULT 'Pending',
            FOREIGN KEY(reservation_id) REFERENCES reservations(id)
        )
    """)

  # Seed sample data if rooms table is empty
  cursor.execute("SELECT COUNT(*) FROM rooms")
  if cursor.fetchone()[0] == 0:
    sample_rooms = [
        ("101", "Single", 500.0, "Available", "Clean"),
        ("102", "Single", 500.0, "Available", "Clean"),
        ("201", "Double", 850.0, "Available", "Clean"),
        ("202", "Double", 850.0, "Available", "Clean"),
        ("301", "Suite", 1500.0, "Available", "Clean"),
        ("302", "Suite", 1500.0, "Available", "Clean"),
        ("401", "Single", 600.0, "Available", "Clean"),
        ("402", "Double", 900.0, "Available", "Clean"),
    ]
    cursor.executemany(
        """
            INSERT OR IGNORE INTO rooms (room_number, room_type, price_per_night, status, cleaning_status)
            VALUES (?, ?, ?, ?, ?)
        """,
        sample_rooms,
    )

  conn.commit()
  conn.close()
  print("Database initialized successfully with tables and sample data!")