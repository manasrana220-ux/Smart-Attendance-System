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

# ── Use __file__-relative path so .env is found regardless of CWD ──────────────
# This fixes the [Errno 11001] getaddrinfo failed error that occurs when
# Electron launches the backend from a different working directory, causing
# SMTP_HOST to remain empty and smtplib.SMTP("", 587) to fail with DNS error.
_THIS_DIR = os.path.dirname(os.path.abspath(__file__))
_ENV_PATH = os.path.join(_THIS_DIR, ".env")

if os.path.exists(_ENV_PATH):
    print(f"[EMAIL SERVICE] Found .env at: {_ENV_PATH}", flush=True)
    with open(_ENV_PATH, "r") as f:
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
    print(f"[EMAIL SERVICE] SMTP_HOST={SMTP_HOST} | SMTP_PORT={SMTP_PORT} | SMTP_USER={SMTP_USER} | ENV={ENV}", flush=True)
else:
    print(f"[EMAIL SERVICE] WARNING: .env NOT found at {_ENV_PATH}. Using env vars.", flush=True)


def _send_smtp(to_email, subject, body_text, timeout=15):
    """
    Raw SMTP send with explicit socket timeout. Raises on failure.
    Timeout prevents indefinite hang when network is slow.
    """
    msg = MIMEMultipart()
    msg['From'] = SMTP_USER
    msg['To'] = to_email
    msg['Subject'] = subject
    msg.attach(MIMEText(body_text, 'plain'))

    # Guard: raise immediately if SMTP_HOST is empty (config not loaded)
    if not SMTP_HOST or not SMTP_HOST.strip():
        raise ValueError(
            f"SMTP_HOST is empty. Check .env at {_ENV_PATH}. "
            "Make sure SMTP_HOST=smtp.gmail.com is present."
        )

    server = smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=timeout)
    server.ehlo()
    server.starttls()
    server.ehlo()
    server.login(SMTP_USER, SMTP_PASS)
    server.send_message(msg)
    server.quit()


def send_email(to_email, subject, body_text, max_retries=3):
    """
    Send email with automatic retry (up to max_retries attempts).
    Retries handle transient DNS/network failures (Errno 11001).
    Auth failures do NOT retry since credentials won't change.
    """
    is_production = (ENV.lower() == "production")

    if not SMTP_USER or not SMTP_PASS:
        if is_production:
            msg = "SMTP credentials missing in Production Mode"
            print(f"[EMAIL ERROR] {msg}. Cannot send email to {to_email}", flush=True)
            return False, msg
        else:
            print(f"[EMAIL MOCK] Would send to {to_email}: {subject}\nBody:\n{body_text}", flush=True)
            return True, "Mock email sent (no SMTP credentials configured)"

    import time
    import socket
    last_error = None

    for attempt in range(1, max_retries + 1):
        try:
            _send_smtp(to_email, subject, body_text)
            print(f"[EMAIL INFO] Sent to {to_email}: {subject} (attempt {attempt})", flush=True)
            return True, "Email sent successfully"

        except socket.gaierror as e:
            # DNS resolution failure — transient network issue, safe to retry
            last_error = f"DNS lookup failed for '{SMTP_HOST}' (Errno 11001). Check internet connection. Detail: {e}"
            print(f"[EMAIL ERROR] Attempt {attempt}/{max_retries}: {last_error}", flush=True)

        except smtplib.SMTPAuthenticationError as e:
            # Wrong credentials — retrying won't help
            last_error = f"SMTP Authentication Failed: {e}"
            print(f"[EMAIL ERROR] {last_error}", flush=True)
            break

        except smtplib.SMTPConnectError as e:
            last_error = f"Cannot connect to {SMTP_HOST}:{SMTP_PORT}: {e}"
            print(f"[EMAIL ERROR] Attempt {attempt}/{max_retries}: {last_error}", flush=True)

        except ValueError as e:
            # Empty SMTP_HOST — config issue, retrying won't help
            last_error = str(e)
            print(f"[EMAIL ERROR] Config error: {last_error}", flush=True)
            break

        except Exception as e:
            last_error = str(e)
            print(f"[EMAIL ERROR] Attempt {attempt}/{max_retries}: {last_error}", flush=True)

        if attempt < max_retries:
            wait = 2 ** (attempt - 1)   # 1s then 2s backoff
            print(f"[EMAIL] Retrying in {wait}s...", flush=True)
            time.sleep(wait)

    print(f"[EMAIL FAILED] All {max_retries} attempts failed for {to_email}. Last: {last_error}", flush=True)
    return False, last_error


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
