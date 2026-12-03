from database import init_db
from exceptions import HotelSystemException
from modules.checkin import check_in, check_out
from modules.guests import add_guest, get_all_guests
from modules.housekeeping import update_cleaning_status
from modules.reservations import create_reservation, get_all_reservations
from modules.rooms import add_room, get_all_rooms, get_available_rooms
from reports import get_occupancy_report, get_revenue_report


def menu():
  init_db()
  while True:
    print("\n=== HOTEL & HOSTEL RESERVATION SYSTEM ===")
    print("1. View All Rooms")
    print("2. View Available Rooms")
    print("3. Add New Room")
    print("4. Register New Guest")
    print("5. Create Reservation")
    print("6. Check-In Guest")
    print("7. Check-Out Guest & Generate Bill")
    print("8. Update Room Cleaning Status")
    print("9. View System Reports")
    print("0. Exit")

    choice = input("\nSelect an option: ").strip()
    try:
      if choice == "1":
        for r in get_all_rooms():
          print(r)
      elif choice == "2":
        for r in get_available_rooms():
          print(r)
      elif choice == "3":
        num = input("Room Number: ")
        rtype = input("Type (Single/Double/Suite): ")
        price = float(input("Price per night: "))
        add_room(num, rtype, price)
        print("Room added successfully!")
      elif choice == "4":
        name = input("Full Name: ")
        phone = input("Phone: ")
        email = input("Email: ")
        gid = add_guest(name, phone, email)
        print(f"Guest registered with ID: {gid}")
      elif choice == "5":
        gid = int(input("Guest ID: "))
        rnum = input("Room Number: ")
        cin = input("Check-In (YYYY-MM-DD): ")
        cout = input("Check-Out (YYYY-MM-DD): ")
        rid = create_reservation(gid, rnum, cin, cout)
        print(f"Reservation confirmed! ID: {rid}")
      elif choice == "6":
        rid = int(input("Reservation ID: "))
        check_in(rid)
        print("Checked-In successfully!")
      elif choice == "7":
        rid = int(input("Reservation ID: "))
        bill = check_out(rid)
        print("Checked-Out! Invoice Details:", bill)
      elif choice == "8":
        rnum = input("Room Number: ")
        status = input("New Cleaning Status (Clean/Dirty/In Progress): ")
        update_cleaning_status(rnum, status)
        print("Cleaning status updated!")
      elif choice == "9":
        print("Occupancy:", get_occupancy_report())
        print("Total Revenue:", get_revenue_report(), "EGP")
      elif choice == "0":
        print("Goodbye!")
        break
      else:
        print("Invalid option.")
    except HotelSystemException as e:
      print(f"[System Error]: {e}")
    except ValueError as e:
      print(f"[Input Error]: {e}")


if __name__ == "__main__":
  menu()