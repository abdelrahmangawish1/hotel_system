from database import get_connection
from exceptions import RoomNotFoundError, ValidationError

VALID_CLEANING_STATUSES = {"Clean", "Dirty", "In Progress"}

def update_cleaning_status(room_number: str, new_status: str):
    if new_status not in VALID_CLEANING_STATUSES:
        raise ValidationError(f"Invalid cleaning status. Choose from {VALID_CLEANING_STATUSES}")
    
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE rooms SET cleaning_status = ? WHERE room_number = ?",
        (new_status, room_number.strip())
    )
    if cursor.rowcount == 0:
        conn.close()
        raise RoomNotFoundError(f"Room {room_number} not found.")
    conn.commit()
    conn.close()

def get_rooms_needing_cleaning() -> list:
    conn = get_connection()
    # جلب الغرف التي ليست نظيفة أو جارٍ تنظيفها
    rooms = conn.execute(
        "SELECT * FROM rooms WHERE cleaning_status != 'Clean' ORDER BY room_number"
    ).fetchall()
    conn.close()
    return [dict(r) for r in rooms]