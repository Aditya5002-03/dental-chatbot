import sqlite3
from datetime import datetime, timedelta

def initialize_db():
    # Connects to the database file (it will create it if it doesn't exist)
    conn = sqlite3.connect("dental_clinic.db")
    cursor = conn.cursor()

    # 1. Create Clinic Availability Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS availability (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            time TEXT NOT NULL,
            is_booked INTEGER DEFAULT 0
        )
    """)

    # 2. Create Appointments Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS appointments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_name TEXT NOT NULL,
            patient_phone TEXT NOT NULL,
            date TEXT NOT NULL,
            time TEXT NOT NULL,
            booked_at TEXT NOT NULL
        )
    """)
    
    conn.commit()
    conn.close()
    print("Database and tables initialized successfully!")

def seed_slots():
    """Helper function to fill the database with dummy open slots for testing"""
    conn = sqlite3.connect("dental_clinic.db")
    cursor = conn.cursor()
    
    # Check if slots are already generated to avoid duplicates
    cursor.execute("SELECT COUNT(*) FROM availability")
    if cursor.fetchone()[0] > 0:
        conn.close()
        return

    # Generate hourly slots (9:00 AM to 4:00 PM) for the next 3 days
    start_date = datetime.now()
    operating_hours = ["09:00", "10:00", "11:00", "13:00", "14:00", "15:00", "16:00"]

    for i in range(1, 4):  # Next 3 days
        target_date = (start_date + timedelta(days=i)).strftime("%Y-%m-%d")
        for slot_time in operating_hours:
            cursor.execute(
                "INSERT INTO availability (date, time, is_booked) VALUES (?, ?, 0)",
                (target_date, slot_time)
            )
            
    conn.commit()
    conn.close()
    print("Generated default open slots for the next 3 days!")

if __name__ == "__main__":
    initialize_db()
    seed_slots()