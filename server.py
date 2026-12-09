import csv
import io
from pathlib import Path

from config import BASE_DIR
from database import init_db
from exceptions import (
    HotelSystemException,
    RoomAlreadyExistsError,
    StaffNotFoundError,
)
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse, Response
from modules.billing import get_all_bills
from modules.checkin import check_in, check_out
from modules.guests import add_guest, get_all_guests, get_guest_directory
from modules.housekeeping import (
    get_rooms_needing_cleaning,
    update_cleaning_status,
)
from modules.management import (
    add_staff_member,
    apply_staff_penalty,
    authenticate_portal_user,
    delete_staff_member,
    get_monthly_target,
    get_staff_members,
    set_monthly_target,
    update_portal_password,
)
from modules.reservations import create_reservation, get_all_reservations
from modules.rooms import add_room, get_all_rooms
from pydantic import BaseModel, Field
from reports import get_occupancy_report, get_revenue_report


app = FastAPI(title="Aurelia OS Hotel Management API")
init_db()


class RoomIn(BaseModel):
  room_number: str = Field(min_length=1)
  room_type: str = Field(min_length=1)
  price_per_night: float = Field(gt=0)


class BulkRoomsRequest(BaseModel):
  start_room: int = Field(gt=0)
  end_room: int = Field(gt=0)
  room_type: str = Field(min_length=1)
  price_per_night: float = Field(gt=0)


class GuestIn(BaseModel):
  full_name: str = Field(min_length=1)
  phone: str = Field(min_length=1)
  email: str = Field(min_length=1)


class ResIn(BaseModel):
  guest_id: int = Field(gt=0)
  room_number: str = Field(min_length=1)
  check_in: str = Field(min_length=1)
  check_out: str = Field(min_length=1)


class HKIn(BaseModel):
  room_number: str = Field(min_length=1)
  status: str = Field(min_length=1)


class AuthIn(BaseModel):
  role: str
  username: str = Field(min_length=1)
  password: str = Field(min_length=1)


class ChangePasswordIn(BaseModel):
  username: str = Field(min_length=1)
  old_password: str = Field(min_length=1)
  new_password: str = Field(min_length=8)


class StaffIn(BaseModel):
  name: str = Field(min_length=1)
  role: str = Field(min_length=1)
  salary: float = Field(gt=0)


class PenaltyIn(BaseModel):
  staff_id: int = Field(gt=0)
  amount: float = Field(gt=0)


class TargetIn(BaseModel):
  target: float = Field(gt=0)


def _bad_request(error: HotelSystemException) -> HTTPException:
  return HTTPException(status_code=400, detail=str(error))


@app.get("/", response_class=HTMLResponse)
def serve_ui():
  page = Path(BASE_DIR) / "templates" / "index.html"
  return page.read_text(encoding="utf-8")


@app.get("/api/overview")
@app.get("/api/reports/overview")
def api_overview():
  return {
      "occupancy": get_occupancy_report(),
      "revenue": get_revenue_report(),
      "rooms": get_all_rooms(),
      "guests": get_guest_directory(),
      "reservations": get_all_reservations(),
      "dirty_rooms": get_rooms_needing_cleaning(),
      "staff": get_staff_members(),
      "monthly_target": get_monthly_target(),
  }


@app.get("/api/rooms")
def api_rooms():
  return get_all_rooms()


@app.get("/api/guests")
def api_guests():
  return get_guest_directory()


@app.get("/api/reservations")
def api_reservations():
  return get_all_reservations()


@app.get("/api/billing")
def api_billing():
  return get_all_bills()


@app.get("/api/housekeeping/alerts")
def api_housekeeping_alerts():
  return get_rooms_needing_cleaning()


@app.get("/api/reports/occupancy")
def api_occupancy_report():
  return get_occupancy_report()


@app.get("/api/reports/revenue")
def api_revenue_report():
  return {"revenue": get_revenue_report()}


@app.get("/api/reports/export.csv")
def export_report_csv():
  output = io.StringIO(newline="")
  writer = csv.writer(output)
  writer.writerow(["Report", "ID", "Name", "Room", "Status", "Amount"])
  occupancy = get_occupancy_report()
  writer.writerow(["Occupancy", "", "", "", "", occupancy["occupancy_rate"]])
  writer.writerow(["Revenue", "", "", "", "", get_revenue_report()])
  for room in get_all_rooms():
    writer.writerow([
        "Room",
        room["room_number"],
        room["room_type"],
        room["room_number"],
        f'{room["status"]} / {room["cleaning_status"]}',
        room["price_per_night"],
    ])
  for bill in get_all_bills():
    writer.writerow([
        "Bill",
        bill["id"],
        bill["full_name"],
        bill["room_number"],
        bill["payment_status"],
        bill["total_amount"],
    ])
  return Response(
      content=output.getvalue(),
      media_type="text/csv; charset=utf-8",
      headers={"Content-Disposition": 'attachment; filename="hotel-report.csv"'},
  )


@app.post("/api/rooms")
def api_add_room(data: RoomIn):
  try:
    add_room(data.room_number, data.room_type, data.price_per_night)
  except HotelSystemException as error:
    raise _bad_request(error) from error
  return {"message": f"Room {data.room_number.strip()} added successfully!"}


@app.post("/api/rooms/bulk")
def create_bulk_rooms(data: BulkRoomsRequest):
  if data.start_room > data.end_room:
    raise HTTPException(
        status_code=400,
        detail="Start room must be less than or equal to end room.",
    )
  if data.end_room - data.start_room + 1 > 200:
    raise HTTPException(
        status_code=400, detail="Cannot add more than 200 rooms at once."
    )

  added_count = 0
  skipped_count = 0
  for room_number in range(data.start_room, data.end_room + 1):
    try:
      add_room(str(room_number), data.room_type, data.price_per_night)
      added_count += 1
    except RoomAlreadyExistsError:
      skipped_count += 1
    except HotelSystemException as error:
      raise _bad_request(error) from error

  return {
      "message": (
          f"Successfully added {added_count} rooms! "
          f"(Skipped {skipped_count} existing)"
      ),
      "added": added_count,
      "skipped": skipped_count,
  }


@app.post("/api/guests")
def api_add_guest(data: GuestIn):
  try:
    guest_id = add_guest(data.full_name, data.phone, data.email)
  except HotelSystemException as error:
    raise _bad_request(error) from error
  return {"message": f"Guest registered! ID: {guest_id}", "id": guest_id}


@app.post("/api/reservations")
def api_add_res(data: ResIn):
  try:
    reservation_id = create_reservation(
        data.guest_id, data.room_number, data.check_in, data.check_out
    )
  except HotelSystemException as error:
    raise _bad_request(error) from error
  return {
      "message": f"Reservation confirmed! ID: {reservation_id}",
      "id": reservation_id,
  }


@app.post("/api/checkin/{res_id}")
def api_checkin(res_id: int):
  try:
    check_in(res_id)
  except HotelSystemException as error:
    raise _bad_request(error) from error
  return {"message": f"Reservation #{res_id} checked in."}


@app.post("/api/checkout/{res_id}")
def api_checkout(res_id: int):
  try:
    bill = check_out(res_id)
  except HotelSystemException as error:
    raise _bad_request(error) from error
  return {"message": "Checked out and invoice generated.", "bill": bill}


@app.post("/api/housekeeping")
def api_housekeeping(data: HKIn):
  try:
    update_cleaning_status(data.room_number, data.status)
  except HotelSystemException as error:
    raise _bad_request(error) from error
  return {
      "message": f"Room {data.room_number.strip()} marked as {data.status}."
  }


@app.post("/api/target")
def update_target(data: TargetIn):
  try:
    set_monthly_target(data.target)
  except HotelSystemException as error:
    raise _bad_request(error) from error
  return {
      "message": f"Monthly target updated successfully to {data.target:g} EGP."
  }


@app.post("/api/staff")
def add_staff(data: StaffIn):
  try:
    staff_id = add_staff_member(data.name, data.role, data.salary)
  except HotelSystemException as error:
    raise _bad_request(error) from error
  return {
      "message": f"Staff member '{data.name.strip()}' added successfully!",
      "id": staff_id,
  }


@app.delete("/api/staff/{staff_id}")
def delete_staff(staff_id: int):
  try:
    delete_staff_member(staff_id)
  except HotelSystemException as error:
    raise HTTPException(status_code=404, detail=str(error)) from error
  return {"message": "Staff member removed successfully!"}


@app.post("/api/staff/penalty")
def apply_penalty(data: PenaltyIn):
  try:
    apply_staff_penalty(data.staff_id, data.amount)
  except StaffNotFoundError as error:
    raise HTTPException(status_code=404, detail=str(error)) from error
  except HotelSystemException as error:
    raise _bad_request(error) from error
  return {"message": "Penalty applied successfully."}


@app.post("/api/change-password")
def change_password(data: ChangePasswordIn):
  try:
    updated = update_portal_password(
        data.username, data.old_password, data.new_password
    )
  except HotelSystemException as error:
    raise _bad_request(error) from error
  if not updated:
    raise HTTPException(status_code=404, detail="User not found.")
  return {"message": f"Password for '{data.username}' updated successfully."}


@app.post("/api/portal")
def api_portal(auth: AuthIn):
  if not authenticate_portal_user(auth.username, auth.password):
    raise HTTPException(status_code=401, detail="Invalid username or password.")
  if auth.role != auth.username or auth.role not in {"owner", "admin", "finance"}:
    raise HTTPException(status_code=403, detail="Role mismatch.")

  if auth.role == "owner":
    return {
        "role": "owner",
        "revenue": get_revenue_report(),
        "occupancy": get_occupancy_report(),
        "rooms": get_all_rooms(),
        "guests": get_all_guests(),
        "reservations": get_all_reservations(),
        "bills": get_all_bills(),
        "staff": get_staff_members(),
        "monthly_target": get_monthly_target(),
    }

  if auth.role == "admin":
    return {
        "role": "admin",
        "rooms": get_all_rooms(),
        "guests": get_all_guests(),
        "reservations": get_all_reservations(),
        "staff": get_staff_members(),
        "alerts": get_rooms_needing_cleaning(),
        "monthly_target": get_monthly_target(),
    }

  revenue = get_revenue_report()
  staff = get_staff_members()
  bills = get_all_bills()
  return {
      "role": "finance",
      "revenue": revenue,
      "tax_collected": round(revenue * 0.14, 2),
      "total_salaries": sum(
          member["salary"] - member["penalties"] for member in staff
      ),
      "staff": staff,
      "bills": bills,
  }


if __name__ == "__main__":
  import uvicorn

  uvicorn.run("server:app", host="127.0.0.1", port=8000, reload=True)
