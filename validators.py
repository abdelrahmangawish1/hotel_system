import math
import re
from exceptions import ValidationError


def validate_email(email: str) -> str:
  if not email or not re.match(r"^[\w\.-]+@[\w\.-]+\.\w+$", email.strip()):
    raise ValidationError(f"Invalid email format: {email}")
  return email.strip()


def validate_phone(phone: str) -> str:
  cleaned = phone.strip()
  if not re.match(r"^\+?\d{10,15}$", cleaned):
    raise ValidationError(f"Invalid phone number: {phone}")
  return cleaned


def validate_positive_number(value: float, field_name: str = "Amount") -> float:
  if value is None:
    raise ValidationError(f"{field_name} must be greater than zero.")
  try:
    number = float(value)
  except (TypeError, ValueError) as error:
    raise ValidationError(f"{field_name} must be a valid number.") from error
  if not math.isfinite(number) or number <= 0:
    raise ValidationError(f"{field_name} must be greater than zero.")
  return number
