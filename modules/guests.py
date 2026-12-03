from database import get_connection
from exceptions import GuestNotFoundError
from validators import validate_email, validate_phone


def add_guest(full_name: str, phone: str, email: str) -> int:
  clean_phone = validate_phone(phone)
  clean_email = validate_email(email)
  conn = get_connection()
  cursor = conn.cursor()
  cursor.execute(
      "INSERT INTO guests (full_name, phone, email) VALUES (?, ?, ?)",
      (full_name.strip(), clean_phone, clean_email),
  )
  guest_id = cursor.lastrowid
  conn.commit()
  conn.close()
  return guest_id


def get_all_guests() -> list:
  conn = get_connection()
  guests = conn.execute("SELECT * FROM guests").fetchall()
  conn.close()
  return [dict(g) for g in guests]


def get_guest_by_id(guest_id: int) -> dict:
  conn = get_connection()
  guest = conn.execute(
      "SELECT * FROM guests WHERE id = ?", (guest_id,)
  ).fetchone()
  conn.close()
  if not guest:
    raise GuestNotFoundError(f"Guest ID {guest_id} not found.")
  return dict(guest)