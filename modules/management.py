from database import get_connection, hash_password, verify_password
from exceptions import StaffNotFoundError, ValidationError
from validators import validate_positive_number


def get_staff_members() -> list:
  conn = get_connection()
  staff = conn.execute("SELECT * FROM staff ORDER BY id").fetchall()
  conn.close()
  return [dict(member) for member in staff]


def add_staff_member(name: str, role: str, salary: float) -> int:
  clean_name = name.strip()
  clean_role = role.strip()
  if not clean_name or not clean_role:
    raise ValidationError("Staff name and role are required.")
  clean_salary = validate_positive_number(salary, "Salary")

  conn = get_connection()
  cursor = conn.execute(
      "INSERT INTO staff (name, role, salary) VALUES (?, ?, ?)",
      (clean_name, clean_role, clean_salary),
  )
  staff_id = cursor.lastrowid
  conn.commit()
  conn.close()
  return staff_id


def delete_staff_member(staff_id: int) -> None:
  conn = get_connection()
  cursor = conn.execute("DELETE FROM staff WHERE id = ?", (staff_id,))
  if cursor.rowcount == 0:
    conn.close()
    raise StaffNotFoundError(f"Staff member {staff_id} not found.")
  conn.commit()
  conn.close()


def apply_staff_penalty(staff_id: int, amount: float) -> None:
  penalty = validate_positive_number(amount, "Penalty")
  conn = get_connection()
  staff = conn.execute(
      "SELECT name, salary, penalties FROM staff WHERE id = ?", (staff_id,)
  ).fetchone()
  if not staff:
    conn.close()
    raise StaffNotFoundError(f"Staff member {staff_id} not found.")
  if staff["penalties"] + penalty > staff["salary"]:
    conn.close()
    raise ValidationError("Penalty cannot exceed the staff member's salary.")
  conn.execute(
      "UPDATE staff SET penalties = penalties + ? WHERE id = ?",
      (penalty, staff_id),
  )
  conn.commit()
  conn.close()


def get_monthly_target() -> float:
  conn = get_connection()
  row = conn.execute(
      "SELECT value FROM system_settings WHERE key = 'monthly_target'"
  ).fetchone()
  conn.close()
  if row is None:
    raise RuntimeError("The monthly target setting has not been initialized.")
  return float(row["value"])


def set_monthly_target(target: float) -> None:
  valid_target = validate_positive_number(target, "Monthly target")
  conn = get_connection()
  conn.execute(
      "UPDATE system_settings SET value = ? WHERE key = 'monthly_target'",
      (valid_target,),
  )
  conn.commit()
  conn.close()


def authenticate_portal_user(username: str, password: str) -> bool:
  conn = get_connection()
  row = conn.execute(
      "SELECT password_hash FROM portal_credentials WHERE username = ?",
      (username,),
  ).fetchone()
  conn.close()
  return bool(row and verify_password(password, row["password_hash"]))


def update_portal_password(
    username: str, old_password: str, new_password: str
) -> bool:
  conn = get_connection()
  row = conn.execute(
      "SELECT password_hash FROM portal_credentials WHERE username = ?",
      (username,),
  ).fetchone()
  if not row:
    conn.close()
    return False
  if not verify_password(old_password, row["password_hash"]):
    conn.close()
    raise ValidationError("Current password is incorrect.")
  conn.execute(
      "UPDATE portal_credentials SET password_hash = ? WHERE username = ?",
      (hash_password(new_password), username),
  )
  conn.commit()
  conn.close()
  return True
