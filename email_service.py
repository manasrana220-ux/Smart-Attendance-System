import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
import database

# Load environment variables for email
SMTP_HOST = os.environ.get("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT = int(os.environ.get("SMTP_PORT", 587))
SMTP_USER = os.environ.get("SMTP_USER", "")
SMTP_PASS = os.environ.get("SMTP_PASS", "")
ENV = os.environ.get("ENV", "development")

if os.path.exists(".env"):
    print("[EMAIL SERVICE] Found .env file, loading credentials...", flush=True)
    with open(".env", "r") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, val = line.split("=", 1)
                key = key.strip()
                val = val.strip()
                if key == "SMTP_HOST": SMTP_HOST = val
                elif key == "SMTP_PORT": SMTP_PORT = int(val)
                elif key == "SMTP_USER": SMTP_USER = val
                elif key == "SMTP_PASS": SMTP_PASS = val
                elif key == "ENV": ENV = val
    print(f"[EMAIL SERVICE] Loaded SMTP_USER: {SMTP_USER} | ENV: {ENV}", flush=True)
else:
    print("[EMAIL SERVICE] WARNING: .env file NOT found!", flush=True)

def send_email(to_email, subject, body_text):
    is_production = (ENV.lower() == "production")
    
    if not SMTP_USER or not SMTP_PASS:
        if is_production:
            print(f"[EMAIL ERROR] SMTP credentials missing in Production Mode. Cannot send email to {to_email}", flush=True)
            return False, "SMTP credentials missing in Production Mode"
        else:
            print(f"[EMAIL MOCK] Would send email to {to_email}: {subject}\nBody:\n{body_text}", flush=True)
            return True, "Mock email sent (no SMTP credentials configured)"
        
    try:
        msg = MIMEMultipart()
        msg['From'] = SMTP_USER
        msg['To'] = to_email
        msg['Subject'] = subject
        msg.attach(MIMEText(body_text, 'plain'))
        
        server = smtplib.SMTP(SMTP_HOST, SMTP_PORT)
        server.starttls()
        server.login(SMTP_USER, SMTP_PASS)
        server.send_message(msg)
        server.quit()
        
        if not is_production:
            print(f"[EMAIL DEV] Sent email to {to_email}: {subject}\nBody:\n{body_text}", flush=True)
        else:
            print(f"[EMAIL INFO] Sent email to {to_email}: {subject}", flush=True)
            
        return True, "Email sent successfully"
    except Exception as e:
        print(f"[EMAIL ERROR] Failed to send email to {to_email}: {e}", flush=True)
        return False, str(e)

def send_otp_email(to_email, otp_code, purpose):
    subject = f"Smart Attendance System - {purpose} OTP"
    body = (
        f"Hello,\n\n"
        f"Your 6-digit OTP code for {purpose} is: {otp_code}\n\n"
        f"This OTP is valid for 5 minutes. Please do not share this code with anyone.\n\n"
        f"Thank you,\nSmart Attendance Support Team"
    )
    return send_email(to_email, subject, body)[0]

def send_reset_confirmation_email(to_email, user_type):
    subject = "Smart Attendance System - Password Reset Successful"
    body = (
        f"Hello,\n\n"
        f"The password for your {user_type} account has been reset successfully.\n\n"
        f"If you did not make this change, please contact administration immediately.\n\n"
        f"Thank you,\nSmart Attendance Security Team"
    )
    return send_email(to_email, subject, body)[0]

def send_present_email(emp_id, emp_name, email_addr, time_str, date_str):
    subject = "Attendance Recorded: Present"
    body = f"Hello {emp_name},\n\nYour attendance has been successfully recorded on {date_str} at {time_str}.\n\nThank you!"
    
    success, status_msg = send_email(email_addr, subject, body)
    
    # Log to database
    database.execute_query(
        "INSERT INTO email_logs (Employee_ID, Type, Sent_At, Status) VALUES (%s, %s, %s, %s)",
        (emp_id, "Present", datetime.now().strftime("%Y-%m-%d %H:%M:%S"), status_msg),
        commit=True
    )
    return success

def send_absent_email(emp_id, emp_name, email_addr, date_str):
    subject = "Attendance Notice: Absent"
    body = f"Hello {emp_name},\n\nYou were marked absent on {date_str} because no attendance was recorded before the daily exit time.\n\nPlease contact administration if this is an error."
    
    success, status_msg = send_email(email_addr, subject, body)
    
    # Log to database
    database.execute_query(
        "INSERT INTO email_logs (Employee_ID, Type, Sent_At, Status) VALUES (%s, %s, %s, %s)",
        (emp_id, "Absent", datetime.now().strftime("%Y-%m-%d %H:%M:%S"), status_msg),
        commit=True
    )
    return success
