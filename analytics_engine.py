import datetime
from database import execute_query

def generate_employee_analytics(employee_id):
    """
    Generates rule-based AI analytics for an employee based on their attendance history.
    Uses pure Python logic to keep it 100% free (no paid LLM APIs).
    """
    try:
        import pandas as pd
        import numpy as np
    except ImportError:
        # Fallback to standard python if pandas is missing
        return _generate_fallback_analytics(employee_id)
        
    print(f"[ANALYTICS] Generating Rule-Based AI Analytics for {employee_id}...", flush=True)
    
    # Fetch data
    records = execute_query(
        "SELECT Date, Time, Status FROM attendance WHERE Employee_ID = %s ORDER BY Date DESC", 
        (employee_id,), fetch_all=True
    )
    
    if not records:
        return _get_default_analytics(employee_id)
        
    df = pd.DataFrame(records)
    df['Date'] = pd.to_datetime(df['Date'])
    
    # 1. Attendance Score
    total_days = len(df)
    present_days = len(df[df['Status'] == 'Present'])
    attendance_score = (present_days / total_days) * 100 if total_days > 0 else 0.0
    
    # 2. Punctuality Score
    # Assuming '09:00:00' is the standard entry time (can be fetched from settings)
    def parse_time(time_val):
        if isinstance(time_val, datetime.timedelta):
            return (datetime.datetime.min + time_val).time()
        elif isinstance(time_val, str):
            return datetime.datetime.strptime(time_val, "%H:%M:%S").time()
        return time_val
        
    df['Time_Obj'] = df['Time'].apply(parse_time)
    
    # Count how many days the employee arrived before 09:15 AM
    threshold_time = datetime.time(9, 15, 0)
    on_time_days = sum(1 for t in df['Time_Obj'] if t <= threshold_time)
    punctuality_score = (on_time_days / total_days) * 100 if total_days > 0 else 0.0
    
    # 3. Productivity Score (mocked based on movement records if available, else tied to punctuality)
    productivity_score = min(100.0, (attendance_score * 0.6) + (punctuality_score * 0.4) + 5)
    
    # 4. Weekly & Monthly Analysis
    now = datetime.datetime.now()
    thirty_days_ago = now - datetime.timedelta(days=30)
    seven_days_ago = now - datetime.timedelta(days=7)
    
    recent_month_df = df[df['Date'] >= thirty_days_ago]
    recent_week_df = df[df['Date'] >= seven_days_ago]
    
    month_present = len(recent_month_df[recent_month_df['Status'] == 'Present'])
    week_present = len(recent_week_df[recent_week_df['Status'] == 'Present'])
    week_late = len(recent_week_df) - week_present # Simplifying 'late' as not purely present/on time
    
    monthly_analysis = f"You attended {month_present} days out of {len(recent_month_df)} in the last 30 days."
    weekly_analysis = f"You were present {week_present} times this week."
    if week_late > 0:
        weekly_analysis += f" You had {week_late} late/absent flags."
        
    # 5. AI Suggestions (Rule-based)
    suggestions = []
    if attendance_score < 80:
        suggestions.append("Your attendance is below 80%. Try to minimize unplanned leaves to improve your score.")
    else:
        suggestions.append(f"Great job! Maintain your current routine to keep your {attendance_score:.1f}% consistency.")
        
    if punctuality_score < 75:
        suggestions.append("You have been arriving late recently. Aim to reach the office before 9:00 AM to boost your punctuality score.")
        
    ai_suggestions = " | ".join(suggestions)
    
    # 6. Trend
    trend = "Stable"
    if attendance_score > 90:
        trend = "Excellent"
    elif attendance_score < 70:
        trend = "Declining"
        
    # Save to Cache (Dialect agnostic Upsert)
    existing = execute_query("SELECT Employee_ID FROM analytics_cache WHERE Employee_ID = %s", (employee_id,), fetch_one=True)
    if existing:
        execute_query("""
            UPDATE analytics_cache SET
                Attendance_Score=%s, Punctuality_Score=%s, Productivity_Score=%s,
                Attendance_Trend=%s, Weekly_Analysis=%s, Monthly_Analysis=%s,
                AI_Suggestions=%s, Last_Updated=CURRENT_TIMESTAMP
            WHERE Employee_ID=%s
        """, (round(attendance_score, 1), round(punctuality_score, 1), round(productivity_score, 1), trend, weekly_analysis, monthly_analysis, ai_suggestions, employee_id), commit=True)
    else:
        execute_query("""
            INSERT INTO analytics_cache 
            (Employee_ID, Attendance_Score, Punctuality_Score, Productivity_Score, Attendance_Trend, Weekly_Analysis, Monthly_Analysis, AI_Suggestions, Last_Updated)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, CURRENT_TIMESTAMP)
        """, (employee_id, round(attendance_score, 1), round(punctuality_score, 1), round(productivity_score, 1), trend, weekly_analysis, monthly_analysis, ai_suggestions), commit=True)
    
    return {
        "Attendance_Score": round(attendance_score, 1),
        "Punctuality_Score": round(punctuality_score, 1),
        "Productivity_Score": round(productivity_score, 1),
        "Attendance_Trend": trend,
        "Weekly_Analysis": weekly_analysis,
        "Monthly_Analysis": monthly_analysis,
        "AI_Suggestions": ai_suggestions
    }

def _get_default_analytics(employee_id):
    return {
        "Attendance_Score": 0.0,
        "Punctuality_Score": 0.0,
        "Productivity_Score": 0.0,
        "Attendance_Trend": "N/A",
        "Weekly_Analysis": "No data for this week.",
        "Monthly_Analysis": "No data for this month.",
        "AI_Suggestions": "Start logging your attendance to unlock personalized AI suggestions."
    }

def _generate_fallback_analytics(employee_id):
    # Fallback if pandas is not installed (just basic rules)
    return _get_default_analytics(employee_id)
