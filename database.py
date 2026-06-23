import os
import sqlite3
import pymysql

# ----------------- LOAD ENVIRONMENT VARIABLES -----------------
env_vars = {
    "DB_HOST": "localhost",
    "DB_USER": "root",
    "DB_PASSWORD": "",
    "DB_NAME": "smart_attendance",
}

# Try reading from .env file
if os.path.exists(".env"):
    with open(".env", "r") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, val = line.split("=", 1)
                env_vars[key.strip()] = val.strip()

DB_HOST = env_vars["DB_HOST"]
DB_USER = env_vars["DB_USER"]
DB_PASSWORD = env_vars["DB_PASSWORD"]
DB_NAME = env_vars["DB_NAME"]

DB_TYPE = "mysql"
connection_error = None

# Attempt MySQL connection to check viability
try:
    # Try to connect without database first to see if MySQL is running
    temp_conn = pymysql.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASSWORD,
        connect_timeout=3
    )
    temp_conn.close()
except Exception as e:
    DB_TYPE = "sqlite"
    connection_error = str(e)
    print(f"[DATABASE] MySQL not available (Error: {e}). Falling back to SQLite.", flush=True)

# Determine Persistent Storage Path
if os.name == 'nt':
    # Windows: %APPDATA%/SmartAttendance/data
    PERSISTENT_DIR = os.path.join(os.environ.get('APPDATA', os.path.expanduser('~')), 'SmartAttendance', 'data')
else:
    # Linux/Mac: ~/.smart_attendance/data
    PERSISTENT_DIR = os.path.join(os.path.expanduser('~'), '.smart_attendance', 'data')

os.makedirs(PERSISTENT_DIR, exist_ok=True)
SQLITE_FILE = os.path.join(PERSISTENT_DIR, "smart_attendance.db")

# --- DATA MIGRATION: Copy old local data to new AppData location if it exists locally ---
import shutil
local_db = "smart_attendance.db"
if os.path.exists(local_db) and not os.path.exists(SQLITE_FILE):
    print(f"[DATA MIGRATION] Moving old local database to {SQLITE_FILE}", flush=True)
    shutil.copy2(local_db, SQLITE_FILE)
    
local_emp_img = "Emp_img"
target_emp_img = os.path.join(PERSISTENT_DIR, "Emp_img")
if os.path.exists(local_emp_img) and not os.path.exists(target_emp_img):
    print(f"[DATA MIGRATION] Moving old Emp_img folder to {target_emp_img}", flush=True)
    shutil.copytree(local_emp_img, target_emp_img)

local_captured = "captured_attendance"
target_captured = os.path.join(PERSISTENT_DIR, "captured_attendance")
if os.path.exists(local_captured) and not os.path.exists(target_captured):
    print(f"[DATA MIGRATION] Moving old captured_attendance folder to {target_captured}", flush=True)
    shutil.copytree(local_captured, target_captured)

def get_connection():
    if DB_TYPE == "mysql":
        # Connect to MySQL (with database auto-selected if created)
        try:
            return pymysql.connect(
                host=DB_HOST,
                user=DB_USER,
                password=DB_PASSWORD,
                database=DB_NAME,
                cursorclass=pymysql.cursors.DictCursor
            )
        except pymysql.err.OperationalError as e:
            # If database doesn't exist yet, connect to server and create it
            conn = pymysql.connect(
                host=DB_HOST,
                user=DB_USER,
                password=DB_PASSWORD,
                cursorclass=pymysql.cursors.DictCursor
            )
            with conn.cursor() as cursor:
                cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_NAME}")
            conn.commit()
            conn.close()
            
            return pymysql.connect(
                host=DB_HOST,
                user=DB_USER,
                password=DB_PASSWORD,
                database=DB_NAME,
                cursorclass=pymysql.cursors.DictCursor
            )
    else:
        # SQLite Connection
        conn = sqlite3.connect(SQLITE_FILE)
        conn.row_factory = sqlite3.Row
        return conn

def translate_query(query):
    if DB_TYPE == "sqlite":
        # Replace MySQL auto_increment and %s placeholder with SQLite syntax
        query = query.replace("AUTO_INCREMENT", "AUTOINCREMENT")
        query = query.replace("%s", "?")
    return query

def execute_query(query, params=None, commit=False, fetch_all=False, fetch_one=False):
    query = translate_query(query)
    conn = get_connection()
    result = None
    try:
        if DB_TYPE == "mysql":
            with conn.cursor() as cursor:
                cursor.execute(query, params or ())
                if commit:
                    conn.commit()
                    result = cursor.lastrowid if "INSERT" in query.upper() else cursor.rowcount
                elif fetch_one:
                    result = cursor.fetchone()
                elif fetch_all:
                    result = cursor.fetchall()
        else:
            # SQLite Cursor
            cursor = conn.cursor()
            cursor.execute(query, params or ())
            if commit:
                conn.commit()
                result = cursor.lastrowid if "INSERT" in query.upper() else cursor.rowcount
            elif fetch_one:
                row = cursor.fetchone()
                result = dict(row) if row else None
            elif fetch_all:
                rows = cursor.fetchall()
                result = [dict(row) for row in rows]
    except Exception as e:
        print(f"Database Error: {e}", flush=True)
        if commit:
            conn.rollback()
        raise e
    finally:
        conn.close()
    return result

def init_db():
    print(f"[DATABASE] Initializing database schema on {DB_TYPE.upper()}...", flush=True)
    
    # 1. Employees Table
    # MySQL uses AUTO_INCREMENT, SQLite uses AUTOINCREMENT but needs INTEGER PRIMARY KEY
    execute_query("""
    CREATE TABLE IF NOT EXISTS employees (
        Employee_ID VARCHAR(50) PRIMARY KEY,
        Name VARCHAR(100) NOT NULL,
        Department VARCHAR(100),
        Email VARCHAR(100),
        Phone_no VARCHAR(20),
        Photo VARCHAR(255)
    )
    """, commit=True)
    
    # 2. Attendance Table
    if DB_TYPE == "mysql":
        execute_query("""
        CREATE TABLE IF NOT EXISTS attendance (
            ID INT AUTO_INCREMENT PRIMARY KEY,
            Employee_ID VARCHAR(50),
            Name VARCHAR(100),
            Date DATE NOT NULL,
            Time TIME NOT NULL,
            Status VARCHAR(20) NOT NULL,
            Captured_Image VARCHAR(255),
            FOREIGN KEY (Employee_ID) REFERENCES employees(Employee_ID) ON DELETE CASCADE
        )
        """, commit=True)
    else:
        execute_query("""
        CREATE TABLE IF NOT EXISTS attendance (
            ID INTEGER PRIMARY KEY AUTOINCREMENT,
            Employee_ID VARCHAR(50),
            Name VARCHAR(100),
            Date DATE NOT NULL,
            Time TIME NOT NULL,
            Status VARCHAR(20) NOT NULL,
            Captured_Image VARCHAR(255),
            FOREIGN KEY (Employee_ID) REFERENCES employees(Employee_ID) ON DELETE CASCADE
        )
        """, commit=True)
        
    # 3. Admins Table
    execute_query("""
    CREATE TABLE IF NOT EXISTS admins (
        Username VARCHAR(50) PRIMARY KEY,
        Password VARCHAR(255) NOT NULL,
        Role VARCHAR(20)
    )
    """, commit=True)
    
    # Notices Table
    if DB_TYPE == "mysql":
        execute_query("""
        CREATE TABLE IF NOT EXISTS notices (
            Notice_ID INT AUTO_INCREMENT PRIMARY KEY,
            Title VARCHAR(100) NOT NULL,
            Message TEXT NOT NULL,
            Created_By VARCHAR(50) DEFAULT 'Admin',
            Created_Time DATETIME DEFAULT CURRENT_TIMESTAMP
        )
        """, commit=True)
    else:
        execute_query("""
        CREATE TABLE IF NOT EXISTS notices (
            Notice_ID INTEGER PRIMARY KEY AUTOINCREMENT,
            Title VARCHAR(100) NOT NULL,
            Message TEXT NOT NULL,
            Created_By VARCHAR(50) DEFAULT 'Admin',
            Created_Time DATETIME DEFAULT CURRENT_TIMESTAMP
        )
        """, commit=True)
    
    # 4. Settings Table
    execute_query("""
    CREATE TABLE IF NOT EXISTS settings (
        ID INT PRIMARY KEY,
        Entry_Time TIME NOT NULL,
        Exit_Time TIME NOT NULL,
        Emails_Enabled BOOLEAN NOT NULL DEFAULT 0
    )
    """, commit=True)
    
    # Seed default settings
    setting = execute_query("SELECT * FROM settings WHERE ID = 1", fetch_one=True)
    if not setting:
        execute_query(
            "INSERT INTO settings (ID, Entry_Time, Exit_Time, Emails_Enabled) VALUES (1, '09:00:00', '17:00:00', 0)",
            commit=True
        )
        
    # 5. Email Logs Table
    if DB_TYPE == "mysql":
        execute_query("""
        CREATE TABLE IF NOT EXISTS email_logs (
            ID INT AUTO_INCREMENT PRIMARY KEY,
            Employee_ID VARCHAR(50),
            Type VARCHAR(20),
            Sent_At DATETIME,
            Status TEXT,
            FOREIGN KEY (Employee_ID) REFERENCES employees(Employee_ID) ON DELETE CASCADE
        )
        """, commit=True)
    else:
        execute_query("""
        CREATE TABLE IF NOT EXISTS email_logs (
            ID INTEGER PRIMARY KEY AUTOINCREMENT,
            Employee_ID VARCHAR(50),
            Type VARCHAR(20),
            Sent_At DATETIME,
            Status TEXT,
            FOREIGN KEY (Employee_ID) REFERENCES employees(Employee_ID) ON DELETE CASCADE
        )
        """, commit=True)

    # Seed default admin if none exists
    admin = execute_query("SELECT * FROM admins WHERE Username = %s", ("admin",), fetch_one=True)
    if not admin:
        # Default password is admin123 (we use simple hash or plain text for setup, let's use a hashed password logic or plain for simplicity, let's hash using hashlib for security out of the box!)
        import hashlib
        hashed_pw = hashlib.sha256("admin123".encode()).hexdigest()
        execute_query(
            "INSERT INTO admins (Username, Password, Role) VALUES (%s, %s, %s)",
            ("admin", hashed_pw, "admin"),
            commit=True
        )
        print("[DATABASE] Default admin seeded. Username: admin, Password: admin123", flush=True)
        
    init_employee_db()
    migrate_db()

def migrate_db():
    print(f"[DATABASE] Running migrations...", flush=True)
    
    migrations = [
        "ALTER TABLE employee_leaves ADD COLUMN Admin_Remarks TEXT",
        "ALTER TABLE employee_leaves ADD COLUMN Approved_By VARCHAR(50)",
        "ALTER TABLE employee_leaves ADD COLUMN Approved_Date DATETIME",
        "ALTER TABLE movement_requests ADD COLUMN Admin_Remarks TEXT",
        "ALTER TABLE movement_requests ADD COLUMN Approved_By VARCHAR(50)",
        "ALTER TABLE movement_requests ADD COLUMN Approved_Date DATETIME",
        "ALTER TABLE sync_metadata ADD COLUMN Action VARCHAR(20) DEFAULT 'Upload'"
    ]
    
    for query in migrations:
        try:
            execute_query(query, commit=True)
        except Exception as e:
            # Column likely already exists
            pass
    print(f"[DATABASE] Migrations complete.", flush=True)

def init_employee_db():
    print(f"[DATABASE] Initializing Employee Panel schema on {DB_TYPE.upper()}...", flush=True)

    execute_query("""
    CREATE TABLE IF NOT EXISTS employee_profiles (
        Employee_ID VARCHAR(50) PRIMARY KEY,
        Username VARCHAR(100) UNIQUE,
        Password VARCHAR(255),
        Designation VARCHAR(100),
        Department VARCHAR(100),
        Joining_Date DATE,
        Mobile_Number VARCHAR(20),
        Email VARCHAR(100),
        Profile_Image VARCHAR(255),
        FOREIGN KEY (Employee_ID) REFERENCES employees(Employee_ID) ON DELETE CASCADE
    )
    """, commit=True)

    if DB_TYPE == "mysql":
        execute_query("""
        CREATE TABLE IF NOT EXISTS employee_leaves (
            Leave_ID INT AUTO_INCREMENT PRIMARY KEY,
            Employee_ID VARCHAR(50),
            Leave_Type VARCHAR(50),
            Start_Date DATE,
            End_Date DATE,
            Reason TEXT,
            Status VARCHAR(20) DEFAULT 'Pending',
            Applied_Date DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (Employee_ID) REFERENCES employees(Employee_ID) ON DELETE CASCADE
        )
        """, commit=True)

        execute_query("""
        CREATE TABLE IF NOT EXISTS office_movements (
            Movement_ID INT AUTO_INCREMENT PRIMARY KEY,
            Employee_ID VARCHAR(50),
            Date DATE,
            Exit_Time TIME,
            Return_Time TIME,
            Duration VARCHAR(20),
            Reason VARCHAR(100),
            Verification_Method VARCHAR(50),
            Verification_Confidence FLOAT,
            Exit_Image VARCHAR(255),
            Return_Image VARCHAR(255),
            GPS_Location VARCHAR(255),
            Status VARCHAR(20),
            FOREIGN KEY (Employee_ID) REFERENCES employees(Employee_ID) ON DELETE CASCADE
        )
        """, commit=True)

        execute_query("""
        CREATE TABLE IF NOT EXISTS movement_requests (
            Request_ID INT AUTO_INCREMENT PRIMARY KEY,
            Employee_ID VARCHAR(50),
            Request_Time DATETIME DEFAULT CURRENT_TIMESTAMP,
            Expected_Return_Time TIME,
            Reason VARCHAR(100),
            Approval_Status VARCHAR(20) DEFAULT 'Pending',
            Remarks TEXT,
            FOREIGN KEY (Employee_ID) REFERENCES employees(Employee_ID) ON DELETE CASCADE
        )
        """, commit=True)

        execute_query("""
        CREATE TABLE IF NOT EXISTS employee_notifications (
            Notification_ID INT AUTO_INCREMENT PRIMARY KEY,
            Employee_ID VARCHAR(50),
            Title VARCHAR(100),
            Message TEXT,
            Type VARCHAR(50),
            Created_Time DATETIME DEFAULT CURRENT_TIMESTAMP,
            Read_Status BOOLEAN DEFAULT 0,
            FOREIGN KEY (Employee_ID) REFERENCES employees(Employee_ID) ON DELETE CASCADE
        )
        """, commit=True)

        execute_query("""
        CREATE TABLE IF NOT EXISTS employee_face_history (
            History_ID INT AUTO_INCREMENT PRIMARY KEY,
            Employee_ID VARCHAR(50),
            Verification_Type VARCHAR(50),
            Verification_Time DATETIME DEFAULT CURRENT_TIMESTAMP,
            Face_Match_Confidence FLOAT,
            Device VARCHAR(100),
            Status VARCHAR(20),
            FOREIGN KEY (Employee_ID) REFERENCES employees(Employee_ID) ON DELETE CASCADE
        )
        """, commit=True)

        execute_query("""
        CREATE TABLE IF NOT EXISTS employee_sessions (
            Session_ID INT AUTO_INCREMENT PRIMARY KEY,
            Employee_ID VARCHAR(50),
            Login_Time DATETIME DEFAULT CURRENT_TIMESTAMP,
            Logout_Time DATETIME,
            Device VARCHAR(100),
            IP_Address VARCHAR(50),
            Status VARCHAR(20) DEFAULT 'Active',
            FOREIGN KEY (Employee_ID) REFERENCES employees(Employee_ID) ON DELETE CASCADE
        )
        """, commit=True)

        execute_query("""
        CREATE TABLE IF NOT EXISTS employee_auth (
            Employee_ID VARCHAR(50) PRIMARY KEY,
            Username VARCHAR(100) UNIQUE,
            Password_Hash VARCHAR(255),
            Email VARCHAR(100) UNIQUE,
            Email_Verified BOOLEAN DEFAULT 0,
            Registration_Date DATETIME,
            Last_Login DATETIME,
            FOREIGN KEY (Employee_ID) REFERENCES employees(Employee_ID) ON DELETE CASCADE
        )
        """, commit=True)

        execute_query("""
        CREATE TABLE IF NOT EXISTS otp_verification (
            OTP_ID INT AUTO_INCREMENT PRIMARY KEY,
            User_Type VARCHAR(20),
            User_ID VARCHAR(50),
            Email VARCHAR(100),
            OTP_Code VARCHAR(6),
            Purpose VARCHAR(50),
            Attempts INT DEFAULT 0,
            Created_Time DATETIME,
            Expiry_Time DATETIME,
            Verification_Status VARCHAR(20) DEFAULT 'Pending'
        )
        """, commit=True)

        execute_query("""
        CREATE TABLE IF NOT EXISTS password_reset_history (
            Reset_ID INT AUTO_INCREMENT PRIMARY KEY,
            User_Type VARCHAR(20),
            User_ID VARCHAR(50),
            Reset_Time DATETIME,
            Device VARCHAR(255),
            IP_Address VARCHAR(50)
        )
        """, commit=True)

        execute_query("""
        CREATE TABLE IF NOT EXISTS login_security_tracking (
            Tracking_ID INT AUTO_INCREMENT PRIMARY KEY,
            User_Type VARCHAR(20),
            User_ID VARCHAR(50),
            Failed_Attempts INT DEFAULT 0,
            Locked_Until DATETIME
        )
        """, commit=True)
    else:
        execute_query("""
        CREATE TABLE IF NOT EXISTS employee_leaves (
            Leave_ID INTEGER PRIMARY KEY AUTOINCREMENT,
            Employee_ID VARCHAR(50),
            Leave_Type VARCHAR(50),
            Start_Date DATE,
            End_Date DATE,
            Reason TEXT,
            Status VARCHAR(20) DEFAULT 'Pending',
            Applied_Date DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (Employee_ID) REFERENCES employees(Employee_ID) ON DELETE CASCADE
        )
        """, commit=True)

        execute_query("""
        CREATE TABLE IF NOT EXISTS office_movements (
            Movement_ID INTEGER PRIMARY KEY AUTOINCREMENT,
            Employee_ID VARCHAR(50),
            Date DATE,
            Exit_Time TIME,
            Return_Time TIME,
            Duration VARCHAR(20),
            Reason VARCHAR(100),
            Verification_Method VARCHAR(50),
            Verification_Confidence FLOAT,
            Exit_Image VARCHAR(255),
            Return_Image VARCHAR(255),
            GPS_Location VARCHAR(255),
            Status VARCHAR(20),
            FOREIGN KEY (Employee_ID) REFERENCES employees(Employee_ID) ON DELETE CASCADE
        )
        """, commit=True)

        execute_query("""
        CREATE TABLE IF NOT EXISTS movement_requests (
            Request_ID INTEGER PRIMARY KEY AUTOINCREMENT,
            Employee_ID VARCHAR(50),
            Request_Time DATETIME DEFAULT CURRENT_TIMESTAMP,
            Expected_Return_Time TIME,
            Reason VARCHAR(100),
            Approval_Status VARCHAR(20) DEFAULT 'Pending',
            Remarks TEXT,
            FOREIGN KEY (Employee_ID) REFERENCES employees(Employee_ID) ON DELETE CASCADE
        )
        """, commit=True)

        execute_query("""
        CREATE TABLE IF NOT EXISTS employee_notifications (
            Notification_ID INTEGER PRIMARY KEY AUTOINCREMENT,
            Employee_ID VARCHAR(50),
            Title VARCHAR(100),
            Message TEXT,
            Type VARCHAR(50),
            Created_Time DATETIME DEFAULT CURRENT_TIMESTAMP,
            Read_Status BOOLEAN DEFAULT 0,
            FOREIGN KEY (Employee_ID) REFERENCES employees(Employee_ID) ON DELETE CASCADE
        )
        """, commit=True)

        execute_query("""
        CREATE TABLE IF NOT EXISTS employee_face_history (
            History_ID INTEGER PRIMARY KEY AUTOINCREMENT,
            Employee_ID VARCHAR(50),
            Verification_Type VARCHAR(50),
            Verification_Time DATETIME DEFAULT CURRENT_TIMESTAMP,
            Face_Match_Confidence FLOAT,
            Device VARCHAR(100),
            Status VARCHAR(20),
            FOREIGN KEY (Employee_ID) REFERENCES employees(Employee_ID) ON DELETE CASCADE
        )
        """, commit=True)

        execute_query("""
        CREATE TABLE IF NOT EXISTS employee_sessions (
            Session_ID INTEGER PRIMARY KEY AUTOINCREMENT,
            Employee_ID VARCHAR(50),
            Login_Time DATETIME DEFAULT CURRENT_TIMESTAMP,
            Logout_Time DATETIME,
            Device VARCHAR(100),
            IP_Address VARCHAR(50),
            Status VARCHAR(20) DEFAULT 'Active',
            FOREIGN KEY (Employee_ID) REFERENCES employees(Employee_ID) ON DELETE CASCADE
        )
        """, commit=True)

        execute_query("""
        CREATE TABLE IF NOT EXISTS employee_auth (
            Employee_ID VARCHAR(50) PRIMARY KEY,
            Username VARCHAR(100) UNIQUE,
            Password_Hash VARCHAR(255),
            Email VARCHAR(100) UNIQUE,
            Email_Verified BOOLEAN DEFAULT 0,
            Registration_Date DATETIME,
            Last_Login DATETIME,
            FOREIGN KEY (Employee_ID) REFERENCES employees(Employee_ID) ON DELETE CASCADE
        )
        """, commit=True)

        execute_query("""
        CREATE TABLE IF NOT EXISTS otp_verification (
            OTP_ID INTEGER PRIMARY KEY AUTOINCREMENT,
            User_Type VARCHAR(20),
            User_ID VARCHAR(50),
            Email VARCHAR(100),
            OTP_Code VARCHAR(6),
            Purpose VARCHAR(50),
            Attempts INTEGER DEFAULT 0,
            Created_Time DATETIME,
            Expiry_Time DATETIME,
            Verification_Status VARCHAR(20) DEFAULT 'Pending'
        )
        """, commit=True)

        execute_query("""
        CREATE TABLE IF NOT EXISTS password_reset_history (
            Reset_ID INTEGER PRIMARY KEY AUTOINCREMENT,
            User_Type VARCHAR(20),
            User_ID VARCHAR(50),
            Reset_Time DATETIME,
            Device VARCHAR(255),
            IP_Address VARCHAR(50)
        )
        """, commit=True)

        execute_query("""
        CREATE TABLE IF NOT EXISTS login_security_tracking (
            Tracking_ID INTEGER PRIMARY KEY AUTOINCREMENT,
            User_Type VARCHAR(20),
            User_ID VARCHAR(50),
            Failed_Attempts INTEGER DEFAULT 0,
            Locked_Until DATETIME
        )
        """, commit=True)

    print(f"[DATABASE] Initializing Cloud Sync schema on {DB_TYPE.upper()}...", flush=True)

    # Dedicated Synchronization Tables (Offline-First Architecture)
    execute_query("""
    CREATE TABLE IF NOT EXISTS sync_metadata (
        Sync_ID INTEGER PRIMARY KEY AUTOINCREMENT,
        Table_Name VARCHAR(50) NOT NULL,
        Record_ID VARCHAR(100) NOT NULL,
        Action VARCHAR(20) DEFAULT 'Upload',
        Sync_Status VARCHAR(20) DEFAULT 'Pending',
        Last_Synced DATETIME,
        Device_ID VARCHAR(100)
    )
    """, commit=True)

    execute_query("""
    CREATE TABLE IF NOT EXISTS sync_logs (
        Log_ID INTEGER PRIMARY KEY AUTOINCREMENT,
        Action VARCHAR(50),
        Timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
        Status VARCHAR(20),
        Error_Message TEXT
    )
    """, commit=True)

    execute_query("""
    CREATE TABLE IF NOT EXISTS user_devices (
        Device_ID VARCHAR(100) PRIMARY KEY,
        User_ID VARCHAR(50) NOT NULL,
        Device_Name VARCHAR(100),
        Device_Type VARCHAR(50),
        Login_Time DATETIME DEFAULT CURRENT_TIMESTAMP,
        Last_Active DATETIME,
        Status VARCHAR(20) DEFAULT 'Active'
    )
    """, commit=True)

    execute_query("""
    CREATE TABLE IF NOT EXISTS cloud_sessions (
        Session_ID VARCHAR(100) PRIMARY KEY,
        User_ID VARCHAR(50) NOT NULL,
        Login_Time DATETIME DEFAULT CURRENT_TIMESTAMP,
        Logout_Time DATETIME,
        Device VARCHAR(100),
        IP_Address VARCHAR(50),
        Session_Status VARCHAR(20) DEFAULT 'Active'
    )
    """, commit=True)

    execute_query("""
    CREATE TABLE IF NOT EXISTS analytics_cache (
        Employee_ID VARCHAR(50) PRIMARY KEY,
        Attendance_Score FLOAT,
        Punctuality_Score FLOAT,
        Productivity_Score FLOAT,
        Attendance_Trend VARCHAR(20),
        Weekly_Analysis TEXT,
        Monthly_Analysis TEXT,
        AI_Suggestions TEXT,
        Last_Updated DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    """, commit=True)

if __name__ == "__main__":
    init_db()
