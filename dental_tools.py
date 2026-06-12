# dental_tools.py
import sqlite3
from langchain_core.tools import tool
from first_aid_data import DENTAL_FIRST_AID

@tool
def check_available_slots(date: str) -> str:
    """
    Queries the database to find all open, unbooked appointment slots for a specific date.
    Input format for date should strictly be 'YYYY-MM-DD'.
    """
    conn = sqlite3.connect("dental_clinic.db")
    cursor = conn.cursor()
    
    cursor.execute(
        "SELECT time FROM availability WHERE date = ? AND is_booked = 0", 
        (date,)
    )
    slots = cursor.fetchall()
    conn.close()
    
    if not slots:
        return f"No available slots found for {date}. Please check another date."
    
    available_times = [slot[0] for slot in slots]
    return f"Available slots on {date}: {', '.join(available_times)}"

@tool
def book_appointment(patient_name: str, patient_phone: str, date: str, time: str) -> str:
    """
    Books an appointment slot for a patient. Updates availability and records the booking.
    Dates must be 'YYYY-MM-DD' and time must be 'HH:MM' (e.g., '10:00').
    """
    conn = sqlite3.connect("dental_clinic.db")
    cursor = conn.cursor()
    
    # Check if the slot is still open
    cursor.execute(
        "SELECT is_booked FROM availability WHERE date = ? AND time = ?", 
        (date, time)
    )
    result = cursor.fetchone()
    
    if not result:
        conn.close()
        return f"The slot {time} on {date} does not exist in our schedule."
    if result[0] == 1:
        conn.close()
        return f"Sorry, the {time} slot on {date} is already taken."
        
    # Mark slot as booked
    cursor.execute(
        "UPDATE availability SET is_booked = 1 WHERE date = ? AND time = ?", 
        (date, time)
    )
    
    # Insert patient details into appointments table
    from datetime import datetime
    booked_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute("""
        INSERT INTO appointments (patient_name, patient_phone, date, time, booked_at)
        VALUES (?, ?, ?, ?, ?)
    """, (patient_name, patient_phone, date, time, booked_at))
    
    conn.commit()
    conn.close()
    return f"Success! Appointment confirmed for {patient_name} on {date} at {time}."

@tool
def get_first_aid_advice(emergency_key: str) -> str:
    """
    Retrieves certified first aid guidance for specific dental conditions.
    Valid emergency keys are: 'knocked_out_tooth', 'toothache'.
    """
    advice = DENTAL_FIRST_AID.get(emergency_key)
    if not advice:
        return "No specific first aid instructions found for that key. Please advise the patient to stay calm and visit the clinic."
    
    steps_str = "\n".join(advice["steps"])
    return f"=== {advice['title']} ({advice['urgency']}) ===\n{steps_str}"