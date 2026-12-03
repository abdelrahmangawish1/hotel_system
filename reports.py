from database import get_connection


def get_occupancy_report() -> dict:
  conn = get_connection()
  cursor = conn.cursor()
  cursor.execute("SELECT COUNT(*) FROM rooms")
  total = cursor.fetchone()[0]

  cursor.execute("SELECT COUNT(*) FROM rooms WHERE status = 'Occupied'")
  occupied = cursor.fetchone()[0]

  cursor.execute("SELECT COUNT(*) FROM rooms WHERE status = 'Available'")
  available = cursor.fetchone()[0]
  conn.close()

  rate = round((occupied / total) * 100, 2) if total > 0 else 0.0
  return {
      "total_rooms": total,
      "occupied": occupied,
      "available": available,
      "occupancy_rate": rate,
  }


def get_revenue_report() -> float:
  conn = get_connection()
  cursor = conn.cursor()
  cursor.execute(
      "SELECT COALESCE(SUM(total_amount), 0) FROM billing WHERE payment_status"
      " = 'Paid'"
  )
  revenue = cursor.fetchone()[0]
  conn.close()
  return round(float(revenue), 2)