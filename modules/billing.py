from datetime import datetime
from config import TAX_RATE
from database import get_connection
from exceptions import InvalidReservationError


def generate_bill(reservation_id: int) -> dict:
  conn = get_connection()
  cursor = conn.cursor()

  res = cursor.execute(
      """
        SELECT r.*, rm.price_per_night
        FROM reservations r
        JOIN rooms rm ON r.room_number = rm.room_number
        WHERE r.id = ?
        """,
      (reservation_id,),
  ).fetchone()

  if not res:
    conn.close()
    raise InvalidReservationError(f"Reservation {reservation_id} not found.")

  d_in = datetime.strptime(res["check_in_date"], "%Y-%m-%d")
  d_out = datetime.strptime(res["check_out_date"], "%Y-%m-%d")
  nights = max((d_out - d_in).days, 1)

  subtotal = nights * res["price_per_night"]
  tax = round(subtotal * TAX_RATE, 2)
  total = round(subtotal + tax, 2)

  cursor.execute(
      """
        INSERT INTO billing (reservation_id, subtotal, tax, total_amount, payment_status)
        VALUES (?, ?, ?, ?, 'Paid')
        """,
      (reservation_id, subtotal, tax, total),
  )
  bill_id = cursor.lastrowid
  conn.commit()
  conn.close()

  return {
      "bill_id": bill_id,
      "reservation_id": reservation_id,
      "nights": nights,
      "subtotal": subtotal,
      "tax": tax,
      "total_amount": total,
      "status": "Paid",
  }