import streamlit as st
from database import init_db
from exceptions import HotelSystemException
from modules.rooms import get_all_rooms, get_available_rooms, add_room
from modules.guests import get_all_guests, add_guest
from modules.reservations import get_all_reservations, create_reservation
from modules.checkin import check_in, check_out
from modules.housekeeping import update_cleaning_status, get_rooms_needing_cleaning
from reports import get_occupancy_report, get_revenue_report

init_db()

st.set_page_config(page_title="Hotel Enterprise System - Codebreakers", page_icon="🏨", layout="wide")

st.title("🏨 Hotel & Hostel Management System")
st.markdown("### Team 1 - Codebreakers | Advanced Enterprise Dashboard")
st.write("---")

# Navigation
st.sidebar.markdown("## 🧭 Navigation Menu")
menu = st.sidebar.selectbox(
    "Choose Action",
    [
        "📊 Dashboard & Reports",
        "🛏️ Rooms Management",
        "👥 Guests Management",
        "📅 Reservations",
        "🔄 Check-In / Check-Out",
        "🧹 Housekeeping",
        "🔒 Management & Finance Portal"
    ]
)

# --- 1. DASHBOARD ---
if menu == "📊 Dashboard & Reports":
    st.header("📊 Executive Dashboard & Analytics")
    occ = get_occupancy_report()
    rev = get_revenue_report()

    col1, col2, col3, col4 = st.columns(4)
    with col1: st.metric("Total Rooms", occ["total_rooms"], "Inventory")
    with col2: st.metric("Occupied Rooms", occ["occupied"], "Active")
    with col3: st.metric("Available Rooms", occ["available"], "Ready")
    with col4: st.metric("Total Revenue", f"{rev:,.2f} EGP", "Paid")

    st.write("")
    st.progress(occ["occupancy_rate"] / 100.0)
    st.info(f"📈 **Occupancy Rate:** {occ['occupancy_rate']}% of total hotel capacity is currently utilized.")

# --- 2. ROOMS ---
elif menu == "🛏️ Rooms Management":
    st.header("🛏️ Rooms Management")
    tab1, tab2 = st.tabs(["📋 Room Inventory", "➕ Add Room"])
    with tab1:
        st.dataframe(get_all_rooms(), use_container_width=True)
    with tab2:
        with st.form("room_f"):
            r_num = st.text_input("Room Number")
            r_type = st.selectbox("Type", ["Single", "Double", "Suite", "Hostel Bed"])
            r_price = st.number_input("Price per Night", min_value=0.0, step=50.0)
            if st.form_submit_button("Save Room"):
                try:
                    add_room(r_num, r_type, r_price)
                    st.success(f"Room {r_num} added!")
                except HotelSystemException as e:
                    st.error(str(e))

# --- 3. GUESTS ---
elif menu == "👥 Guests Management":
    st.header("👥 Guests Database")
    tab1, tab2 = st.tabs(["📋 Guest List", "➕ Register Guest"])
    with tab1:
        st.dataframe(get_all_guests(), use_container_width=True)
    with tab2:
        with st.form("guest_f"):
            g_name = st.text_input("Full Name")
            g_phone = st.text_input("Phone")
            g_email = st.text_input("Email")
            if st.form_submit_button("Register"):
                try:
                    gid = add_guest(g_name, g_phone, g_email)
                    st.success(f"Registered with ID: {gid}")
                except HotelSystemException as e:
                    st.error(str(e))

# --- 4. RESERVATIONS ---
elif menu == "📅 Reservations":
    st.header("📅 Reservations Center")
    tab1, tab2 = st.tabs(["📋 All Reservations", "➕ New Booking"])
    with tab1:
        st.dataframe(get_all_reservations(), use_container_width=True)
    with tab2:
        with st.form("res_f"):
            gid = st.number_input("Guest ID", min_value=1, step=1)
            rnum = st.text_input("Room Number")
            cin = st.date_input("Check-In")
            cout = st.date_input("Check-Out")
            if st.form_submit_button("Book"):
                try:
                    rid = create_reservation(int(gid), rnum, str(cin), str(cout))
                    st.success(f"Booked! Reservation ID: {rid}")
                except HotelSystemException as e:
                    st.error(str(e))

# --- 5. CHECK-IN / CHECK-OUT ---
elif menu == "🔄 Check-In / Check-Out":
    st.header("🔄 Front Desk Operations")
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("📥 Check-In")
        with st.form("ci"):
            rid_in = st.number_input("Reservation ID", min_value=1, step=1, key="in_k")
            if st.form_submit_button("Check-In"):
                try:
                    check_in(int(rid_in))
                    st.success("Checked-in successfully!")
                except HotelSystemException as e:
                    st.error(str(e))
    with col2:
        st.subheader("📤 Check-Out & Billing")
        with st.form("co"):
            rid_out = st.number_input("Reservation ID", min_value=1, step=1, key="out_k")
            if st.form_submit_button("Check-Out"):
                try:
                    bill = check_out(int(rid_out))
                    st.success("Checked-out and invoice generated!")
                    st.json(bill)
                except HotelSystemException as e:
                    st.error(str(e))

# --- 6. HOUSEKEEPING ---
elif menu == "🧹 Housekeeping":
    st.header("🧹 Housekeeping & Maintenance Dashboard")
    
    st.subheader("⚠️ Rooms Requiring Cleaning or Maintenance")
    dirty_rooms = get_rooms_needing_cleaning()
    if dirty_rooms:
        st.dataframe(dirty_rooms, use_container_width=True)
    else:
        st.success("🌟 Excellent! All rooms are fully cleaned and ready.")

    with st.form("hk_update"):
        rnum = st.text_input("Room Number to Update")
        status = st.selectbox("Set Cleaning Status", ["Clean", "Dirty", "In Progress"])
        if st.form_submit_button("Update Cleaning Status"):
            try:
                update_cleaning_status(rnum, status)
                st.success(f"Room {rnum} status updated to {status}!")
            except HotelSystemException as e:
                st.error(str(e))

# --- 7. DETAILED MANAGEMENT & FINANCE PORTAL ---
elif menu == "🔒 Management & Finance Portal":
    st.header("🔒 Secure Enterprise Portals")
    
    portal_choice = st.selectbox("Select Portal", ["Choose...", "General Management (Admin)", "Financial Audit & Treasury (Finance)"])
    
    if portal_choice == "General Management (Admin)":
        admin_pass = st.text_input("Enter Admin Master Password", type="password")
        if admin_pass == "admin123":
            st.success("🔓 Admin Access Verified")
            st.markdown("---")
            st.subheader("🛠️ Executive Administrative Control Center")
            
            # تفاصيل واسعة للمدير
            col_a, col_b, col_c = st.columns(3)
            with col_a: st.metric("Total Rooms Managed", len(get_all_rooms()))
            with col_b: st.metric("Total Registered Guests", len(get_all_guests()))
            with col_c: st.metric("Total Reservations Recorded", len(get_all_reservations()))
            
            st.markdown("#### 📊 System Overview Logs & State")
            st.dataframe(get_all_rooms(), use_container_width=True)
            
            st.markdown("#### ⚠️ Operational Housekeeping Alerts")
            alert_rooms = get_rooms_needing_cleaning()
            if alert_rooms:
                st.warning(f"There are {len(alert_rooms)} rooms currently dirty or under maintenance.")
                st.dataframe(alert_rooms, use_container_width=True)
            else:
                st.success("No housekeeping alerts. All rooms are clean.")
                
        elif admin_pass != "":
            st.error("❌ Invalid Admin Password!")

    elif portal_choice == "Financial Audit & Treasury (Finance)":
        fin_pass = st.text_input("Enter Finance Department PIN", type="password")
        if fin_pass == "finance123":
            st.success("🔓 Finance Department Access Verified")
            st.markdown("---")
            st.subheader("💰 Treasury, Invoices & Revenue Audit Center")
            
            # تفاصيل مالية شاملة
            total_rev = get_revenue_report()
            col_f1, col_f2, col_f3 = st.columns(3)
            with col_f1: st.metric("Total Certified Revenue", f"{total_rev:,.2f} EGP")
            with col_f2: st.metric("Standard Applied Tax Rate", "14.0%")
            with col_f3: st.metric("Estimated Tax Collected", f"{total_rev * 0.14:,.2f} EGP")
            
            st.markdown("#### 📑 Financial Detailed Statements")
            # جلب فواتير مادية تفصيلية من الداتا بيس
            from database import get_connection
            conn = get_connection()
            billing_records = conn.execute("""
                SELECT b.id AS bill_id, b.reservation_id, g.full_name, r.room_number, 
                       b.subtotal, b.tax, b.total_amount, b.payment_status
                FROM billing b
                JOIN reservations res ON b.reservation_id = res.id
                JOIN guests g ON res.guest_id = g.id
                JOIN rooms r ON res.room_number = r.room_number
            """).fetchall()
            conn.close()
            
            if billing_records:
                st.dataframe([dict(row) for row in billing_records], use_container_width=True)
            else:
                st.info("No billing invoices generated yet. Complete a check-out to view statements.")
                
        elif fin_pass != "":
            st.error("❌ Invalid Finance PIN!")