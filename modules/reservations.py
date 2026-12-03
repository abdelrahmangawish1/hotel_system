from datetime import datetime
from database import get_connection
from exceptions import InvalidReservationError
from modules.guests import get_guest_by_id
from modules.rooms import get_room_by_number


def create_reservation(
    guest_id: int, room_number: str, check_in: str, check_out: str
) -> int:
  get_guest_by_id(guest_id)
  room = get_room_by_number(room_number)

  try:
    d_in = datetime.strptime(check_in, "%Y-%m-%d")
    d_out = datetime.strptime(check_out, "%Y-%m-%d")
  except ValueError:
    raise InvalidReservationError("Dates must be in YYYY-MM-DD format.")

  if d_out <= d_in:
    raise InvalidReservationError("Check-out date must be after check-in date.")

  conn = get_connection()
  cursor = conn.cursor()

  # Check date overlap for active reservations
  cursor.execute(
      """
        SELECT COUNT(*) FROM reservations
        WHERE room_number = ?
          AND status IN ('Confirmed', 'Checked-In')
          AND NOT (check_out_date <= ? OR check_in_date >= ?)
        """,
      (room["room_number"], check_in, check_out),
  )
  if cursor.fetchone()[0] > 0:
    conn.close()
    raise InvalidReservationError(
        f"Room {room_number} is already booked for these dates."
    )

  cursor.execute(
      """
        INSERT INTO reservations (guest_id, room_number, check_in_date, check_out_date, status)
        VALUES (?, ?, ?, ?, 'Confirmed')
        """,
      (guest_id, room["room_number"], check_in, check_out),
  )
  res_id = cursor.lastrowid
  conn.commit()
  conn.close()
  return res_id


def get_all_reservations() -> list:
  conn = get_connection()
  rows = conn.execute("""
        SELECT r.*, g.full_name
        FROM reservations r
        JOIN guests g ON r.guest_id = g.id
        ORDER BY r.id DESC
    """).fetchall()
  conn.close()
  return [dict(row) for row in rows]