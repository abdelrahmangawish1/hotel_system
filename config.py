# ==========================================
# Project: Hotel & Hostel Reservation System
# Team: Codebreakers
# Created by: Abdelrahman GAWISH & Jana ELEWISY (Team 1)
# ==========================================

import os

# تحديد المسار الأساسي للمشروع ومسار مجلد البيانات
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")

# التأكد من وجود مجلد data لو مش موجود
os.makedirs(DATA_DIR, exist_ok=True)

# مسار ملف قاعدة البيانات SQLite
DB_PATH = os.path.join(DATA_DIR, "hotel.db")

# الثوابت العامة للسيستم
TAX_RATE = 0.14  # نسبة الضريبة 14%