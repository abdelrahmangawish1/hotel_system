from database import get_connection
from exceptions import InvalidReservationError
from modules.billing import generate_bill


def check_in(reservation_id: int):
  conn = get_connection()
  cursor = conn.cursor()
  res = cursor.execute(
      "SELECT * FROM reservations WHERE id = ?", (reservation_id,)
  ).fetchone()

  if not res or res["status"] != "Confirmed":
    conn.close()
    raise InvalidReservationError(
        "Reservation cannot be checked in (invalid ID or status)."
    )

  cursor.execute(
      "UPDATE reservations SET status = 'Checked-In' WHERE id = ?",
      (reservation_id,),
  )
  cursor.execute(
      "UPDATE rooms SET status = 'Occupied' WHERE room_number = ?",
      (res["room_number"],),
  )
  conn.commit()
  conn.close()


def check_out(reservation_id: int) -> dict:
  conn = get_connection()
  cursor = conn.cursor()
  res = cursor.execute(
      "SELECT * FROM reservations WHERE id = ?", (reservation_id,)
  ).fetchone()

  if not res or res["status"] != "Checked-In":
    conn.close()
    raise InvalidReservationError(
        "Reservation cannot be checked out (not currently checked in)."
    )

  cursor.execute(
      "UPDATE reservations SET status = 'Checked-Out' WHERE id = ?",
      (reservation_id,),
  )
  cursor.execute(
      "UPDATE rooms SET status = 'Available', cleaning_status = 'Dirty' WHERE"
      " room_number = ?",
      (res["room_number"],),
  )
  conn.commit()
  conn.close()

  return generate_bill(reservation_id)