import hashlib
import hmac
import secrets
import sqlite3
from config import DB_PATH


DEFAULT_STAFF = (
    (1, "أحمد حامد", "Head Receptionist", 7500.0, 0.0),
    (2, "محمود إبراهيم", "Maintenance Lead", 6000.0, 0.0),
    (3, "سارة محمد", "Senior Accountant", 9000.0, 0.0),
)
DEFAULT_PORTAL_CREDENTIALS = {
    "owner": "owner123",
    "admin": "admin123",
    "finance": "finance123",
}
PASSWORD_HASH_ITERATIONS = 200_000


def hash_password(password: str) -> str:
  salt = secrets.token_bytes(16)
  digest = hashlib.pbkdf2_hmac(
      "sha256", password.encode("utf-8"), salt, PASSWORD_HASH_ITERATIONS
  )
  return f"{salt.hex()}${digest.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
  try:
    salt_hex, digest_hex = stored_hash.split("$", 1)
    salt = bytes.fromhex(salt_hex)
    expected_digest = bytes.fromhex(digest_hex)
  except (ValueError, TypeError):
    return False

  actual_digest = hashlib.pbkdf2_hmac(
      "sha256", password.encode("utf-8"), salt, PASSWORD_HASH_ITERATIONS
  )
  return hmac.compare_digest(actual_digest, expected_digest)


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

  cursor.execute("""
        CREATE TABLE IF NOT EXISTS staff (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            role TEXT NOT NULL,
            salary REAL NOT NULL CHECK (salary > 0),
            penalties REAL NOT NULL DEFAULT 0 CHECK (penalties >= 0)
        )
    """)

  cursor.execute("""
        CREATE TABLE IF NOT EXISTS system_settings (
            key TEXT PRIMARY KEY,
            value REAL NOT NULL
        )
    """)

  cursor.execute("""
        CREATE TABLE IF NOT EXISTS portal_credentials (
            username TEXT PRIMARY KEY,
            password_hash TEXT NOT NULL
        )
    """)

  cursor.execute(
      "INSERT OR IGNORE INTO system_settings (key, value) VALUES (?, ?)",
      ("monthly_target", 75000.0),
  )
  cursor.executemany(
      """
        INSERT OR IGNORE INTO staff (id, name, role, salary, penalties)
        VALUES (?, ?, ?, ?, ?)
      """,
      DEFAULT_STAFF,
  )
  for username, password in DEFAULT_PORTAL_CREDENTIALS.items():
    cursor.execute(
        """
        INSERT OR IGNORE INTO portal_credentials (username, password_hash)
        VALUES (?, ?)
        """,
        (username, hash_password(password)),
    )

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