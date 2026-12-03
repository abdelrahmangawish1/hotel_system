import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from database import init_db
from modules.rooms import get_available_rooms
from modules.guests import add_guest
from modules.reservations import create_reservation
from modules.checkin import check_in, check_out
from reports import get_revenue_report


def run_tests():
  init_db()
  available = get_available_rooms()
  assert len(available) > 0, "No available rooms found!"

  test_room = available[0]["room_number"]
  gid = add_guest("Test User", "01099887766", "testuser@example.com")
  rid = create_reservation(gid, test_room, "2026-12-01", "2026-12-04")

  check_in(rid)
  bill = check_out(rid)

  assert bill["nights"] == 3, "Nights calculation mismatch!"
  assert get_revenue_report() > 0, "Revenue should be updated!"
  print("All integration tests passed successfully! Bill generated:", bill)


if __name__ == "__main__":
  run_tests()