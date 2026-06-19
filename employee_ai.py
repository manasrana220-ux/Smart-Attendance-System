import os
import datetime
from collections import defaultdict
import database

def get_employee_analytics(employee_id):
    """
    Computes Attendance Analytics for a specific employee.
    """
    # Read all attendance for this employee
    records = database.execute_query(
        "SELECT * FROM attendance WHERE Employee_ID = %s ORDER BY Date ASC, Time ASC",
        (employee_id,),
        fetch_all=True
    )
    
    if not records:
        return {
            "attendance_rate": 0,
            "consistency": "Unknown",
            "punctuality_score": 0,
            "average_check_in": "-",
            "recommendation": "No attendance records found."
        }
        
    # Process records
    total_days = 0
    present_days = 0
    late_days = 0
    
    check_in_times = []
    
    # Group by date
    daily_records = defaultdict(list)
    for r in records:
        daily_records[r["Date"]].append(r)
        
    total_days = len(daily_records)
    
    for date, day_records in daily_records.items():
        # Check-in is the first record of the day
        check_in = day_records[0]
        
        if check_in["Status"] == "Present":
            present_days += 1
            
            # Parse time
            try:
                # If Time is a string
                if isinstance(check_in["Time"], str):
                    t = datetime.datetime.strptime(check_in["Time"], "%H:%M:%S").time()
                else:
                    # If Time is already a datetime.timedelta or time object (mysql returns timedelta)
                    t_str = str(check_in["Time"])
                    # Parse timedelta string like "09:15:00"
                    if len(t_str.split(":")) == 3:
                        h, m, s = map(int, t_str.split(":"))
                        t = datetime.time(h, m, s)
                    else:
                        t = datetime.time(9, 0, 0)
                        
                check_in_times.append(t)
                
                # Check if late (assuming 09:15 is late threshold)
                if t.hour > 9 or (t.hour == 9 and t.minute > 15):
                    late_days += 1
            except Exception as e:
                print(f"Time parse error: {e}")
                pass

    attendance_rate = int((present_days / total_days) * 100) if total_days > 0 else 0
    
    # Consistency
    if attendance_rate >= 95:
        consistency = "Excellent"
    elif attendance_rate >= 85:
        consistency = "Good"
    elif attendance_rate >= 75:
        consistency = "Average"
    else:
        consistency = "Needs Improvement"
        
    # Punctuality Score
    punctuality_score = int(((present_days - late_days) / present_days) * 100) if present_days > 0 else 0
    
    # Average Check-In
    avg_check_in_str = "-"
    if check_in_times:
        avg_minutes = sum(t.hour * 60 + t.minute for t in check_in_times) / len(check_in_times)
        avg_h = int(avg_minutes // 60)
        avg_m = int(avg_minutes % 60)
        avg_check_in_str = f"{avg_h:02d}:{avg_m:02d}"
        
    # Recommendations
    if punctuality_score < 80:
        recommendation = "Try checking in before 9:00 AM to improve your punctuality score."
    elif attendance_rate < 90:
        recommendation = "Your attendance is below average. Try to minimize unexpected leaves."
    elif consistency == "Excellent":
        recommendation = "Maintain your punctuality to achieve Perfect Attendance."
    else:
        recommendation = "Your attendance consistency is looking good."
        
    return {
        "attendance_rate": attendance_rate,
        "consistency": consistency,
        "punctuality_score": punctuality_score,
        "average_check_in": avg_check_in_str,
        "recommendation": recommendation,
        "total_days": total_days,
        "present_days": present_days,
        "absent_days": total_days - present_days,
        "late_days": late_days
    }
