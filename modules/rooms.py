import sqlite3
from database import get_connection
from exceptions import RoomAlreadyExistsError, RoomNotFoundError, ValidationError
from validators import validate_positive_number


def add_room(room_number: str, room_type: str, price_per_night: float):
  clean_room_number = room_number.strip()
  clean_room_type = room_type.strip()
  if not clean_room_number or not clean_room_type:
    raise ValidationError("Room number and room type are required.")
  price = validate_positive_number(price_per_night, "Price per night")
  conn = get_connection()
  try:
    conn.execute(
        "INSERT INTO rooms (room_number, room_type, price_per_night, status,"
        " cleaning_status) VALUES (?, ?, ?, 'Available', 'Clean')",
        (clean_room_number, clean_room_type, price),
    )
    conn.commit()
  except sqlite3.IntegrityError:
    raise RoomAlreadyExistsError(f"Room {room_number} already exists.")
  finally:
    conn.close()


def get_all_rooms() -> list:
  conn = get_connection()
  rooms = conn.execute("SELECT * FROM rooms ORDER BY room_number").fetchall()
  conn.close()
  return [dict(r) for r in rooms]


def get_available_rooms() -> list:
  conn = get_connection()
  rooms = conn.execute(
      "SELECT * FROM rooms WHERE status = 'Available' AND cleaning_status ="
      " 'Clean'"
  ).fetchall()
  conn.close()
  return [dict(r) for r in rooms]


def get_room_by_number(room_number: str) -> dict:
  conn = get_connection()
  room = conn.execute(
      "SELECT * FROM rooms WHERE room_number = ?", (room_number.strip(),)
  ).fetchone()
  conn.close()
  if not room:
    raise RoomNotFoundError(f"Room {room_number} not found.")
  return dict(room)