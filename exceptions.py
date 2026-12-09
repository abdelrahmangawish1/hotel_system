# ==========================================
# Project: Hotel & Hostel Reservation System
# Team: Codebreakers
# Created by: Abdelrahman (Team 1)
# ==========================================


class HotelSystemException(Exception):
  """Base exception for all system errors."""

  pass


class RoomNotFoundError(HotelSystemException):
  """Raised when the requested room is not found."""

  pass


class RoomAlreadyExistsError(HotelSystemException):
  """Raised when trying to add a room with an existing number."""

  pass


class GuestNotFoundError(HotelSystemException):
  """Raised when the guest is not found."""

  pass


class StaffNotFoundError(HotelSystemException):
  """Raised when the requested staff member is not found."""

  pass


class InvalidReservationError(HotelSystemException):
  """Raised when the reservation is invalid or has date conflicts."""

  pass


class ValidationError(HotelSystemException):
  """Raised when input validation fails (e.g., email or phone)."""

  pass