from database import get_connection, init_db
from exceptions import HotelSystemException
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from modules.checkin import check_in, check_out
from modules.guests import add_guest, get_all_guests
from modules.housekeeping import (
    get_rooms_needing_cleaning,
    update_cleaning_status,
)
from modules.reservations import create_reservation, get_all_reservations
from modules.rooms import add_room, get_all_rooms
from pydantic import BaseModel
from reports import get_occupancy_report, get_revenue_report

app = FastAPI()
init_db()

PORTAL_CREDENTIALS = {
    "owner": "owner123",
    "admin": "admin123",
    "finance": "finance123",
}

SYSTEM_SETTINGS = {"monthly_target": 75000.0}

STAFF_MEMBERS = [
    {
        "id": 1,
        "name": "أحمد حامد",
        "role": "Head Receptionist",
        "salary": 7500,
        "penalties": 0,
    },
    {
        "id": 2,
        "name": "محمود إبراهيم",
        "role": "Maintenance Lead",
        "salary": 6000,
        "penalties": 0,
    },
    {
        "id": 3,
        "name": "سارة محمد",
        "role": "Senior Accountant",
        "salary": 9000,
        "penalties": 0,
    },
]


class RoomIn(BaseModel):
  room_number: str
  room_type: str
  price_per_night: float


# تم زيادة الحد الأقصى هنا إلى 200 غرفة دفعة واحدة
class BulkRoomsRequest(BaseModel):
  start_room: int
  end_room: int
  room_type: str
  price_per_night: float


class GuestIn(BaseModel):
  full_name: str
  phone: str
  email: str


class ResIn(BaseModel):
  guest_id: int
  room_number: str
  check_in: str
  check_out: str


class HKIn(BaseModel):
  room_number: str
  status: str


class AuthIn(BaseModel):
  role: str
  username: str
  password: str


class ChangePasswordIn(BaseModel):
  username: str
  old_password: str
  new_password: str


class StaffIn(BaseModel):
  name: str
  role: str
  salary: float


class PenaltyIn(BaseModel):
  staff_id: int
  amount: float


class TargetIn(BaseModel):
  target: float


@app.get("/", response_class=HTMLResponse)
def serve_ui():
  with open("templates/index.html", "r", encoding="utf-8") as f:
    return f.read()


@app.get("/api/overview")
def api_overview():
  conn = get_connection()
  rooms = [dict(r) for r in conn.execute("SELECT * FROM rooms").fetchall()]
  guests_raw = conn.execute("SELECT * FROM guests").fetchall()

  guests = []
  for g in guests_raw:
    g_dict = dict(g)
    res = conn.execute(
        "SELECT room_number FROM reservations WHERE guest_id = ? ORDER BY id DESC"
        " LIMIT 1",
        (g_dict["id"],),
    ).fetchone()
    g_dict["room_number"] = res["room_number"] if res else "Not Assigned"
    guests.append(g_dict)

  reservations = [
      dict(r)
      for r in conn.execute(
          "SELECT res.*, g.full_name FROM reservations res JOIN guests g ON"
          " res.guest_id = g.id"
      ).fetchall()
  ]

  conn.close()

  return {
      "occupancy": get_occupancy_report(),
      "revenue": get_revenue_report(),
      "rooms": rooms,
      "guests": guests,
      "reservations": reservations,
      "dirty_rooms": get_rooms_needing_cleaning(),
      "staff": STAFF_MEMBERS,
      "monthly_target": SYSTEM_SETTINGS["monthly_target"],
  }


@app.post("/api/rooms")
def api_add_room(data: RoomIn):
  try:
    add_room(data.room_number, data.room_type, data.price_per_night)
    return {"message": f"Room {data.room_number} added successfully!"}
  except HotelSystemException as e:
    raise HTTPException(status_code=400, detail=str(e))


# API لإضافة مجموعة غرف دفعة واحدة مع السماح حتى 200 غرفة
@app.post("/api/rooms/bulk")
def create_bulk_rooms(data: BulkRoomsRequest):
  if data.start_room > data.end_room:
    raise HTTPException(
        status_code=400,
        detail="Start room must be less than or equal to end room",
    )
  if (data.end_room - data.start_room) > 200:
    raise HTTPException(
        status_code=400, detail="Cannot add more than 200 rooms at once"
    )

  added_count = 0
  skipped_count = 0

  for r_num in range(data.start_room, data.end_room + 1):
    try:
      add_room(str(r_num), data.room_type, data.price_per_night)
      added_count += 1
    except Exception:
      skipped_count += 1

  return {
      "message": (
          f"Successfully added {added_count} rooms! (Skipped {skipped_count}"
          " existing)"
      )
  }


@app.post("/api/guests")
def api_add_guest(data: GuestIn):
  try:
    gid = add_guest(data.full_name, data.phone, data.email)
    return {"message": f"Guest registered! ID: {gid}", "id": gid}
  except HotelSystemException as e:
    raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/reservations")
def api_add_res(data: ResIn):
  try:
    rid = create_reservation(
        data.guest_id, data.room_number, data.check_in, data.check_out
    )
    return {"message": f"Reservation confirmed! ID: {rid}", "id": rid}
  except HotelSystemException as e:
    raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/checkin/{res_id}")
def api_checkin(res_id: int):
  try:
    check_in(res_id)
    return {"message": f"Reservation #{res_id} Checked-In!"}
  except HotelSystemException as e:
    raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/checkout/{res_id}")
def api_checkout(res_id: int):
  try:
    bill = check_out(res_id)
    return {"message": "Checked-Out & Invoice Generated!", "bill": bill}
  except HotelSystemException as e:
    raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/housekeeping")
def api_hk(data: HKIn):
  try:
    update_cleaning_status(data.room_number, data.status)
    return {"message": f"Room {data.room_number} marked as {data.status}"}
  except HotelSystemException as e:
    raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/target")
def update_target(data: TargetIn):
  SYSTEM_SETTINGS["monthly_target"] = data.target
  return {"message": f"Monthly Target updated successfully to {data.target} EGP!"}


@app.post("/api/staff")
def add_staff(data: StaffIn):
  new_id = max([s["id"] for s in STAFF_MEMBERS], default=0) + 1
  STAFF_MEMBERS.append({
      "id": new_id,
      "name": data.name,
      "role": data.role,
      "salary": data.salary,
      "penalties": 0,
  })
  return {"message": f"Staff member '{data.name}' added successfully!"}


@app.delete("/api/staff/{staff_id}")
def delete_staff(staff_id: int):
  global STAFF_MEMBERS
  STAFF_MEMBERS = [s for s in STAFF_MEMBERS if s["id"] != staff_id]
  return {"message": f"Staff member removed successfully!"}


@app.post("/api/staff/penalty")
def apply_penalty(data: PenaltyIn):
  for s in STAFF_MEMBERS:
    if s["id"] == data.staff_id:
      s["penalties"] += data.amount
      return {"message": f"Penalty applied successfully to {s['name']}!"}
  raise HTTPException(status_code=404, detail="Staff not found!")


@app.post("/api/change-password")
def change_password(data: ChangePasswordIn):
  if data.username in PORTAL_CREDENTIALS:
    if PORTAL_CREDENTIALS[data.username] == data.old_password:
      PORTAL_CREDENTIALS[data.username] = data.new_password
      return {
          "message": f"Password for '{data.username}' updated successfully!"
      }
    else:
      raise HTTPException(status_code=400, detail="Current password is incorrect!")
  raise HTTPException(status_code=404, detail="User not found!")


@app.post("/api/portal")
def api_portal(auth: AuthIn):
  if (
      auth.username not in PORTAL_CREDENTIALS
      or PORTAL_CREDENTIALS[auth.username] != auth.password
  ):
    raise HTTPException(status_code=401, detail="Invalid Username or Password!")

  conn = get_connection()

  if auth.role == "owner" and auth.username == "owner":
    rooms = [dict(r) for r in conn.execute("SELECT * FROM rooms").fetchall()]
    guests = [dict(g) for g in conn.execute("SELECT * FROM guests").fetchall()]
    reservations = [
        dict(res) for res in conn.execute("SELECT * FROM reservations").fetchall()
    ]
    bills = [dict(b) for b in conn.execute("SELECT * FROM billing").fetchall()]
    rev = get_revenue_report()
    occ = get_occupancy_report()
    conn.close()
    return {
        "role": "owner",
        "revenue": rev,
        "occupancy": occ,
        "rooms": rooms,
        "guests": guests,
        "reservations": reservations,
        "bills": bills,
        "staff": STAFF_MEMBERS,
        "monthly_target": SYSTEM_SETTINGS["monthly_target"],
    }
  elif auth.role == "admin" and auth.username == "admin":
    rooms = get_all_rooms()
    guests = get_all_guests()
    reservations = get_all_reservations()
    conn.close()
    return {
        "role": "admin",
        "rooms": rooms,
        "guests": guests,
        "reservations": reservations,
        "staff": STAFF_MEMbergs,
        "alerts": get_rooms_needing_cleaning(),
        "monthly_target": SYSTEM_SETTINGS["monthly_target"],
    }
  elif auth.role == "finance" and auth.username == "finance":
    bills = conn.execute(
        "SELECT b.id AS bill_id, b.reservation_id, g.full_name, r.room_number,"
        " b.subtotal, b.tax, b.total_amount, b.payment_status FROM billing b JOIN"
        " reservations res ON b.reservation_id = res.id JOIN guests g ON"
        " res.guest_id = g.id JOIN rooms r ON res.room_number = r.room_number"
    ).fetchall()
    conn.close()
    rev = get_revenue_report()
    total_salaries = sum([s["salary"] - s["penalties"] for s in STAFF_MEMBERS])
    return {
        "role": "finance",
        "revenue": rev,
        "tax_collected": round(rev * 0.14, 2),
        "total_salaries": total_salaries,
        "staff": STAFF_MEMBERS,
        "bills": [dict(b) for b in bills],
    }

  conn.close()
  raise HTTPException(status_code=403, detail="Role mismatch!")


if __name__ == "__main__":
  import uvicorn

  uvicorn.run("server:app", host="127.0.0.1", port=8000, reload=True)