from database import get_connection
from exceptions import GuestNotFoundError, ValidationError
from validators import validate_email, validate_phone


def add_guest(full_name: str, phone: str, email: str) -> int:
  clean_name = full_name.strip()
  if not clean_name:
    raise ValidationError("Full name is required.")
  clean_phone = validate_phone(phone)
  clean_email = validate_email(email)
  conn = get_connection()
  cursor = conn.cursor()
  cursor.execute(
      "INSERT INTO guests (full_name, phone, email) VALUES (?, ?, ?)",
      (clean_name, clean_phone, clean_email),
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


def get_guest_directory() -> list:
  conn = get_connection()
  guests = conn.execute(
      """
        SELECT g.*,
               COALESCE(
                   (SELECT r.room_number FROM reservations r
                    WHERE r.guest_id = g.id ORDER BY r.id DESC LIMIT 1),
                   'Not Assigned'
               ) AS room_number
        FROM guests g
        ORDER BY g.id DESC
        """
  ).fetchall()
  conn.close()
  return [dict(guest) for guest in guests]


def get_guest_by_id(guest_id: int) -> dict:
  conn = get_connection()
  guest = conn.execute(
      "SELECT * FROM guests WHERE id = ?", (guest_id,)
  ).fetchone()
  conn.close()
  if not guest:
    raise GuestNotFoundError(f"Guest ID {guest_id} not found.")
  return dict(guest)