import bcrypt
import random
import re
import datetime
import uuid
from flask import Blueprint, request, jsonify
import database
import employee_ai
import backup_manager

employee_bp = Blueprint('employee', __name__)

# In-memory session store: token -> { "employee_id": employee_id, "last_active": datetime.datetime }
ACTIVE_SESSIONS = {}

def generate_token(employee_id):
    token = str(uuid.uuid4())
    ACTIVE_SESSIONS[token] = {
        "employee_id": employee_id,
        "last_active": datetime.datetime.now()
    }
    return token

def verify_token(req):
    auth_header = req.headers.get('Authorization')
    if auth_header:
        try:
            token = auth_header.split(" ")[1]
            session = ACTIVE_SESSIONS.get(token)
            if session:
                now = datetime.datetime.now()
                last_active = session["last_active"]
                if now - last_active > datetime.timedelta(minutes=30):
                    ACTIVE_SESSIONS.pop(token, None)
                    return None
                session["last_active"] = now
                return session["employee_id"]
        except Exception:
            return None
    return None

from functools import wraps

def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        emp_id = verify_token(request)
        if not emp_id:
            return jsonify({"success": False, "message": "Unauthorized"}), 401
        current_user = {"Employee_ID": emp_id}
        return f(current_user, *args, **kwargs)
    return decorated


def is_password_strong(password):
    if len(password) < 8:
        return False
    if not re.search(r"[A-Z]", password):
        return False
    if not re.search(r"[a-z]", password):
        return False
    if not re.search(r"\d", password):
        return False
    if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", password):
        return False
    return True

def hash_password_bcrypt(password):
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
    return hashed.decode('utf-8')

def check_password_bcrypt(hashed_pw, password):
    try:
        return bcrypt.checkpw(password.encode('utf-8'), hashed_pw.encode('utf-8'))
    except Exception:
        return False

def check_lockout(user_id, user_type):
    tracking = database.execute_query(
        "SELECT * FROM login_security_tracking WHERE User_ID = %s AND User_Type = %s",
        (user_id, user_type), fetch_one=True
    )
    if tracking and tracking.get("Locked_Until"):
        locked_until_str = tracking["Locked_Until"]
        try:
            locked_until = datetime.datetime.strptime(locked_until_str.split(".")[0], "%Y-%m-%d %H:%M:%S")
            now = datetime.datetime.now()
            if now < locked_until:
                remaining_sec = (locked_until - now).total_seconds()
                return True, int(remaining_sec // 60) + 1
        except Exception as e:
            print(f"[SECURITY] Lockout parsing error: {e}", flush=True)
    return False, 0

def record_failed_login(user_id, user_type):
    tracking = database.execute_query(
        "SELECT * FROM login_security_tracking WHERE User_ID = %s AND User_Type = %s",
        (user_id, user_type), fetch_one=True
    )
    now = datetime.datetime.now()
    if not tracking:
        database.execute_query(
            "INSERT INTO login_security_tracking (User_Type, User_ID, Failed_Attempts, Locked_Until) VALUES (%s, %s, 1, NULL)",
            (user_type, user_id), commit=True
        )
        return False, 1
    else:
        attempts = tracking["Failed_Attempts"] + 1
        if attempts >= 3:
            locked_until = (now + datetime.timedelta(minutes=15)).strftime("%Y-%m-%d %H:%M:%S")
            database.execute_query(
                "UPDATE login_security_tracking SET Failed_Attempts = %s, Locked_Until = %s WHERE User_ID = %s AND User_Type = %s",
                (attempts, locked_until, user_id, user_type), commit=True
            )
            return True, 15
        else:
            database.execute_query(
                "UPDATE login_security_tracking SET Failed_Attempts = %s WHERE User_ID = %s AND User_Type = %s",
                (attempts, user_id, user_type), commit=True
            )
            return False, attempts

def reset_failed_logins(user_id, user_type):
    database.execute_query(
        "UPDATE login_security_tracking SET Failed_Attempts = 0, Locked_Until = NULL WHERE User_ID = %s AND User_Type = %s",
        (user_id, user_type), commit=True
    )

def check_otp_rate_limit(email, user_type):
    one_hour_ago = (datetime.datetime.now() - datetime.timedelta(hours=1)).strftime("%Y-%m-%d %H:%M:%S")
    count_row = database.execute_query(
        "SELECT COUNT(*) as count FROM otp_verification WHERE Email = %s AND User_Type = %s AND Created_Time > %s",
        (email, user_type, one_hour_ago), fetch_one=True
    )
    if count_row and count_row["count"] >= 5:
        return True
    return False

def generate_and_save_otp(user_id, user_type, email, purpose):
    database.execute_query(
        "UPDATE otp_verification SET Verification_Status = 'Expired' WHERE User_ID = %s AND User_Type = %s AND Purpose = %s AND Verification_Status = 'Pending'",
        (user_id, user_type, purpose), commit=True
    )
    
    otp_code = "".join([str(random.randint(0, 9)) for _ in range(6)])
    now = datetime.datetime.now()
    expiry = now + datetime.timedelta(minutes=5)
    
    database.execute_query(
        """INSERT INTO otp_verification (User_Type, User_ID, Email, OTP_Code, Purpose, Attempts, Created_Time, Expiry_Time, Verification_Status)
           VALUES (%s, %s, %s, %s, %s, 0, %s, %s, 'Pending')""",
        (user_type, user_id, email, otp_code, purpose, now.strftime("%Y-%m-%d %H:%M:%S"), expiry.strftime("%Y-%m-%d %H:%M:%S")),
        commit=True
    )
    
    import email_service
    email_service.send_otp_email(email, otp_code, purpose)
    return otp_code

@employee_bp.route('/auth/login', methods=['POST'])
def employee_login():
    data = request.json
    username = data.get('username')
    password = data.get('password')
    
    if not username or not password:
        return jsonify({"success": False, "message": "Missing credentials"}), 400
        
    # Check lockout
    is_locked, mins_left = check_lockout(username, 'Employee')
    if is_locked:
        return jsonify({"success": False, "message": f"Account locked due to multiple failed attempts. Try again in {mins_left} minutes."}), 403

    # ================= CLOUD AUTHENTICATION ATTEMPT =================
    try:
        from sync_manager import sync_manager
        import datetime
        cloud_success, cloud_data = sync_manager.authenticate(username, password)
        if cloud_success:
            # Successfully authenticated with the central cloud DB
            # We need to cache the user locally for offline access
            now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            hashed_pw = hash_password_bcrypt(password)
            emp_id = cloud_data.get('employee_id', username)
            
            # Upsert local auth cache
            auth_record = database.execute_query("SELECT * FROM employee_auth WHERE Employee_ID = %s", (emp_id,), fetch_one=True)
            if auth_record:
                database.execute_query("UPDATE employee_auth SET Password_Hash = %s, Last_Login = %s WHERE Employee_ID = %s", (hashed_pw, now_str, emp_id), commit=True)
            else:
                database.execute_query("INSERT INTO employee_auth (Employee_ID, Username, Password_Hash, Last_Login) VALUES (%s, %s, %s, %s)", (emp_id, username, hashed_pw, now_str), commit=True)
                
            # Upsert local profile cache
            profile_record = database.execute_query("SELECT * FROM employee_profiles WHERE Employee_ID = %s", (emp_id,), fetch_one=True)
            if profile_record:
                database.execute_query("UPDATE employee_profiles SET Name = %s, Department = %s, Designation = %s WHERE Employee_ID = %s", (cloud_data.get('name'), cloud_data.get('department'), cloud_data.get('designation'), emp_id), commit=True)
            else:
                database.execute_query("INSERT INTO employee_profiles (Employee_ID, Username, Password, Name, Department, Designation) VALUES (%s, %s, %s, %s, %s, %s)", (emp_id, username, hashed_pw, cloud_data.get('name'), cloud_data.get('department'), cloud_data.get('designation')), commit=True)
            
            # Upsert base employee for attendance logic
            base_emp = database.execute_query("SELECT * FROM employees WHERE Employee_ID = %s", (emp_id,), fetch_one=True)
            if not base_emp:
                database.execute_query("INSERT INTO employees (Employee_ID, Name, Department) VALUES (%s, %s, %s)", (emp_id, cloud_data.get('name', username), cloud_data.get('department')), commit=True)
                
            token = generate_token(emp_id)
            return jsonify({
                "success": True,
                "token": token,
                "employee": cloud_data,
                "source": "cloud"
            })
    except Exception as e:
        print(f"[CLOUD AUTH] Error or offline: {e}", flush=True)
    # ================= END CLOUD AUTHENTICATION =================

    auth = database.execute_query(
        "SELECT * FROM employee_auth WHERE Username = %s OR Employee_ID = %s",
        (username, username), fetch_one=True
    )
    
    device = request.headers.get('User-Agent', 'Unknown Device')
    ip_address = request.remote_addr or '127.0.0.1'
    now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    if auth:
        if check_password_bcrypt(auth['Password_Hash'], password):
            reset_failed_logins(auth['Employee_ID'], 'Employee')
            
            database.execute_query(
                "UPDATE employee_auth SET Last_Login = %s WHERE Employee_ID = %s",
                (now_str, auth['Employee_ID']), commit=True
            )
            
            database.execute_query(
                """INSERT INTO employee_sessions (Employee_ID, Login_Time, Device, IP_Address, Status)
                   VALUES (%s, %s, %s, %s, 'Success')""",
                (auth['Employee_ID'], now_str, device, ip_address), commit=True
            )
            
            token = generate_token(auth['Employee_ID'])
            
            profile = database.execute_query(
                "SELECT * FROM employee_profiles WHERE Employee_ID = %s",
                (auth['Employee_ID'],), fetch_one=True
            )
            
            return jsonify({
                "success": True, 
                "token": token, 
                "employee": profile or {
                    "Employee_ID": auth["Employee_ID"],
                    "Username": auth["Username"],
                    "Email": auth["Email"]
                }
            })
        else:
            is_lock_triggered, attempt_count = record_failed_login(auth['Employee_ID'], 'Employee')
            
            database.execute_query(
                """INSERT INTO employee_sessions (Employee_ID, Login_Time, Device, IP_Address, Status)
                   VALUES (%s, %s, %s, %s, 'Failed (Incorrect Password)')""",
                (auth['Employee_ID'], now_str, device, ip_address), commit=True
            )
            
            if is_lock_triggered:
                return jsonify({"success": False, "message": "Account locked due to 3 failed attempts. Locked for 15 minutes."}), 403
            return jsonify({"success": False, "message": f"Invalid password. Attempt {attempt_count}/3."}), 401
            
    else:
        # Fallback to check base employees
        emp = database.execute_query(
            "SELECT * FROM employees WHERE Employee_ID = %s",
            (username,), fetch_one=True
        )
        if emp:
            if password == "employee123":
                hashed_pw = hash_password_bcrypt(password)
                
                database.execute_query(
                    """INSERT INTO employee_auth (Employee_ID, Username, Password_Hash, Email, Email_Verified, Registration_Date)
                       VALUES (%s, %s, %s, %s, 1, %s)""",
                    (emp['Employee_ID'], emp['Employee_ID'], hashed_pw, emp['Email'], now_str),
                    commit=True
                )
                
                profile = database.execute_query(
                    "SELECT * FROM employee_profiles WHERE Employee_ID = %s",
                    (emp['Employee_ID'],), fetch_one=True
                )
                if not profile:
                    database.execute_query(
                        """INSERT INTO employee_profiles (Employee_ID, Username, Password, Designation, Department, Email, Mobile_Number)
                           VALUES (%s, %s, %s, 'Employee', %s, %s, %s)""",
                        (emp['Employee_ID'], emp['Employee_ID'], hashed_pw, emp['Department'], emp['Email'], emp['Phone_no']),
                        commit=True
                    )
                
                reset_failed_logins(emp['Employee_ID'], 'Employee')
                
                database.execute_query(
                    """INSERT INTO employee_sessions (Employee_ID, Login_Time, Device, IP_Address, Status)
                       VALUES (%s, %s, %s, %s, 'Success (First Time)')""",
                    (emp['Employee_ID'], now_str, device, ip_address), commit=True
                )
                
                token = generate_token(emp['Employee_ID'])
                return jsonify({"success": True, "token": token, "employee": emp})
            else:
                is_lock_triggered, attempt_count = record_failed_login(emp['Employee_ID'], 'Employee')
                
                database.execute_query(
                    """INSERT INTO employee_sessions (Employee_ID, Login_Time, Device, IP_Address, Status)
                       VALUES (%s, %s, %s, %s, 'Failed (Incorrect Password)')""",
                    (emp['Employee_ID'], now_str, device, ip_address), commit=True
                )
                
                if is_lock_triggered:
                    return jsonify({"success": False, "message": "Account locked due to 3 failed attempts. Locked for 15 minutes."}), 403
                return jsonify({"success": False, "message": f"Invalid password. Attempt {attempt_count}/3."}), 401
                
        return jsonify({"success": False, "message": "User not found"}), 404

@employee_bp.route('/dashboard', methods=['GET'])
def get_dashboard():
    emp_id = verify_token(request)
    if not emp_id:
        return jsonify({"success": False, "message": "Unauthorized"}), 401
        
    profile = database.execute_query("SELECT * FROM employee_profiles WHERE Employee_ID = %s", (emp_id,), fetch_one=True)
    if not profile:
        # Get from standard employees
        profile = database.execute_query("SELECT * FROM employees WHERE Employee_ID = %s", (emp_id,), fetch_one=True)
        
    # Get today's attendance
    today = datetime.date.today().strftime("%Y-%m-%d")
    today_att = database.execute_query(
        "SELECT Status, Time FROM attendance WHERE Employee_ID = %s AND Date = %s",
        (emp_id, today), fetch_one=True
    )
    
    # Get leave balance (Mocked: standard 20 days)
    taken_leaves = database.execute_query(
        "SELECT COUNT(*) as count FROM employee_leaves WHERE Employee_ID = %s AND Status = 'Approved'",
        (emp_id,), fetch_one=True
    )
    leave_balance = 20 - (taken_leaves['count'] if taken_leaves else 0)
    
    # Get movement status
    movements = database.execute_query(
        "SELECT * FROM office_movements WHERE Employee_ID = %s AND Date = %s ORDER BY Movement_ID DESC LIMIT 1",
        (emp_id, today), fetch_one=True
    )
    movement_status = "Inside"
    if movements and not movements['Return_Time']:
        movement_status = "Outside"
        
    return jsonify({
        "success": True, 
        "profile": profile,
        "today_status": today_att['Status'] if today_att else "Not Marked",
        "check_in_time": today_att['Time'] if today_att else None,
        "leave_balance": leave_balance,
        "movement_status": movement_status
    })



@employee_bp.route('/attendance', methods=['GET'])
def get_attendance():
    emp_id = verify_token(request)
    if not emp_id:
        return jsonify({"success": False, "message": "Unauthorized"}), 401
        
    records = database.execute_query(
        "SELECT * FROM attendance WHERE Employee_ID = %s ORDER BY Date DESC",
        (emp_id,), fetch_all=True
    )
    return jsonify({"success": True, "records": records})

@employee_bp.route('/leave/apply', methods=['POST'])
def apply_leave():
    emp_id = verify_token(request)
    if not emp_id:
        return jsonify({"success": False, "message": "Unauthorized"}), 401
        
    data = request.json
    database.execute_query(
        """INSERT INTO employee_leaves (Employee_ID, Leave_Type, Start_Date, End_Date, Reason)
           VALUES (%s, %s, %s, %s, %s)""",
        (emp_id, data.get('type'), data.get('startDate'), data.get('endDate'), data.get('reason')),
        commit=True
    )
    
    # TRIGGER BACKUP & SYNC
    import backup_manager
    backup_manager.trigger_backup()
    try:
        import sync_manager
        sync_manager.push_sync()
    except: pass
    
    return jsonify({"success": True, "message": "Leave applied successfully"})

@employee_bp.route('/leave', methods=['GET'])
def get_leaves():
    emp_id = verify_token(request)
    if not emp_id:
        return jsonify({"success": False, "message": "Unauthorized"}), 401
        
    leaves = database.execute_query(
        "SELECT * FROM employee_leaves WHERE Employee_ID = %s ORDER BY Leave_ID DESC",
        (emp_id,), fetch_all=True
    )
    return jsonify({"success": True, "leaves": leaves})

@employee_bp.route('/movement/request', methods=['POST'])
def request_movement():
    emp_id = verify_token(request)
    if not emp_id:
        return jsonify({"success": False, "message": "Unauthorized"}), 401
        
    data = request.json
    database.execute_query(
        """INSERT INTO movement_requests (Employee_ID, Expected_Return_Time, Reason, Remarks)
           VALUES (%s, %s, %s, %s)""",
        (emp_id, data.get('expectedReturn'), data.get('reason'), data.get('remarks')),
        commit=True
    )
    
    # Auto-approve for demo REMOVED
    
    # TRIGGER BACKUP & SYNC
    import backup_manager
    backup_manager.trigger_backup()
    try:
        import sync_manager
        sync_manager.push_sync()
    except: pass
    
    return jsonify({"success": True, "message": "Outside request submitted. Pending Admin approval."})

@employee_bp.route('/movement', methods=['GET'])
def get_movements():
    emp_id = verify_token(request)
    if not emp_id:
        return jsonify({"success": False, "message": "Unauthorized"}), 401
        
    movements = database.execute_query(
        "SELECT * FROM office_movements WHERE Employee_ID = %s ORDER BY Movement_ID DESC",
        (emp_id,), fetch_all=True
    )
    requests = database.execute_query(
        "SELECT * FROM movement_requests WHERE Employee_ID = %s ORDER BY Request_ID DESC",
        (emp_id,), fetch_all=True
    )
    return jsonify({"success": True, "movements": movements if movements else [], "requests": requests if requests else []})



@employee_bp.route('/register/validate-id', methods=['POST'])
def validate_registration_id():
    data = request.json
    employee_id = data.get('employee_id')
    if not employee_id:
        return jsonify({"success": False, "message": "Employee ID is required"}), 400
        
    emp = database.execute_query(
        "SELECT * FROM employees WHERE Employee_ID = %s",
        (employee_id,), fetch_one=True
    )
    if not emp:
        return jsonify({"success": False, "message": "Employee ID does not exist in the system."}), 404
        
    # Check if already registered
    auth = database.execute_query(
        "SELECT * FROM employee_auth WHERE Employee_ID = %s",
        (employee_id,), fetch_one=True
    )
    if auth:
        return jsonify({"success": False, "message": "Employee ID is already registered."}), 409
        
    return jsonify({
        "success": True,
        "name": emp["Name"],
        "department": emp["Department"],
        "designation": "Employee"
    })

@employee_bp.route('/register', methods=['POST'])
def register_employee():
    data = request.json
    employee_id = data.get('employee_id')
    email = data.get('email')
    mobile = data.get('mobile_number')
    username = data.get('username')
    password = data.get('password')
    confirm_password = data.get('confirm_password')
    
    if not all([employee_id, email, mobile, username, password, confirm_password]):
        return jsonify({"success": False, "message": "All fields are required"}), 400
        
    if password != confirm_password:
        return jsonify({"success": False, "message": "Passwords do not match"}), 400
        
    if not is_password_strong(password):
        return jsonify({"success": False, "message": "Password must be at least 8 characters long, contain an uppercase letter, a lowercase letter, a number, and a special character."}), 400
        
    # Verify employee exists and not registered
    emp = database.execute_query("SELECT * FROM employees WHERE Employee_ID = %s", (employee_id,), fetch_one=True)
    if not emp:
        return jsonify({"success": False, "message": "Employee ID does not exist in system."}), 404
        
    existing_auth = database.execute_query("SELECT * FROM employee_auth WHERE Employee_ID = %s", (employee_id,), fetch_one=True)
    if existing_auth:
        return jsonify({"success": False, "message": "Employee ID is already registered"}), 409
        
    # Check unique username/email in employee_auth
    dup = database.execute_query("SELECT * FROM employee_auth WHERE Username = %s OR Email = %s", (username, email), fetch_one=True)
    if dup:
        if dup["Username"].lower() == username.lower():
            return jsonify({"success": False, "message": "Username is already taken"}), 409
        return jsonify({"success": False, "message": "Email is already registered"}), 409
        
    # Check OTP rate limits
    if check_otp_rate_limit(email, 'Employee'):
        return jsonify({"success": False, "message": "Maximum 5 OTP requests per hour reached. Please try again later."}), 429
        
    # Generate and send OTP
    generate_and_save_otp(employee_id, 'Employee', email, 'Registration')
    return jsonify({"success": True, "message": "OTP has been sent to your registered email address."})

@employee_bp.route('/send-otp', methods=['POST'])
def send_otp():
    data = request.json
    user_id = data.get('user_id')
    email = data.get('email')
    purpose = data.get('purpose')
    user_type = data.get('user_type', 'Employee')
    
    if not all([user_id, email, purpose]):
        return jsonify({"success": False, "message": "Missing required fields"}), 400
        
    if check_otp_rate_limit(email, user_type):
        return jsonify({"success": False, "message": "Maximum 5 OTP requests per hour reached. Please try again later."}), 429
        
    generate_and_save_otp(user_id, user_type, email, purpose)
    return jsonify({"success": True, "message": "OTP has been sent to your email address."})

@employee_bp.route('/verify-otp', methods=['POST'])
def verify_otp():
    data = request.json
    user_id = data.get('user_id')
    otp_code = data.get('otp_code')
    purpose = data.get('purpose')
    user_type = data.get('user_type', 'Employee')
    registration_data = data.get('registration_data')
    
    if not all([user_id, otp_code, purpose]):
        return jsonify({"success": False, "message": "Missing required fields"}), 400
        
    otp_record = database.execute_query(
        "SELECT * FROM otp_verification WHERE User_ID = %s AND User_Type = %s AND Purpose = %s AND Verification_Status = 'Pending' ORDER BY OTP_ID DESC LIMIT 1",
        (user_id, user_type, purpose), fetch_one=True
    )
    
    if not otp_record:
        return jsonify({"success": False, "message": "No active OTP found. Please request a new one."}), 404
        
    # Check expiry
    expiry_str = otp_record["Expiry_Time"]
    try:
        expiry = datetime.datetime.strptime(expiry_str.split(".")[0], "%Y-%m-%d %H:%M:%S")
        if datetime.datetime.now() > expiry:
            database.execute_query(
                "UPDATE otp_verification SET Verification_Status = 'Expired' WHERE OTP_ID = %s",
                (otp_record["OTP_ID"],), commit=True
            )
            return jsonify({"success": False, "message": "OTP has expired. Please request a new one."}), 400
    except Exception:
        pass
        
    # Check attempts
    attempts = otp_record["Attempts"] + 1
    if attempts > 3:
        database.execute_query(
            "UPDATE otp_verification SET Verification_Status = 'Failed' WHERE OTP_ID = %s",
            (otp_record["OTP_ID"],), commit=True
        )
        return jsonify({"success": False, "message": "Maximum OTP verification attempts exceeded."}), 400
        
    # Verify code
    if otp_record["OTP_Code"] == otp_code:
        database.execute_query(
            "UPDATE otp_verification SET Verification_Status = 'Verified', Attempts = %s WHERE OTP_ID = %s",
            (attempts, otp_record["OTP_ID"]), commit=True
        )
        
        # If registration, complete registration immediately!
        if purpose == 'Registration' and registration_data:
            hashed_pw = hash_password_bcrypt(registration_data["password"])
            now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            # Create employee_auth
            database.execute_query(
                """INSERT INTO employee_auth (Employee_ID, Username, Password_Hash, Email, Email_Verified, Registration_Date)
                   VALUES (%s, %s, %s, %s, 1, %s)""",
                (user_id, registration_data["username"], hashed_pw, registration_data["email"], now_str),
                commit=True
            )
            
            # Create/update employee_profiles
            emp = database.execute_query("SELECT * FROM employees WHERE Employee_ID = %s", (user_id,), fetch_one=True)
            dept = emp["Department"] if emp else "General"
            
            profile = database.execute_query("SELECT * FROM employee_profiles WHERE Employee_ID = %s", (user_id,), fetch_one=True)
            if not profile:
                database.execute_query(
                    """INSERT INTO employee_profiles (Employee_ID, Username, Password, Designation, Department, Email, Mobile_Number)
                       VALUES (%s, %s, %s, 'Employee', %s, %s, %s)""",
                    (user_id, registration_data["username"], hashed_pw, dept, registration_data["email"], registration_data["mobile_number"]),
                    commit=True
                )
            else:
                database.execute_query(
                    """UPDATE employee_profiles SET Username = %s, Password = %s, Email = %s, Mobile_Number = %s WHERE Employee_ID = %s""",
                    (registration_data["username"], hashed_pw, registration_data["email"], registration_data["mobile_number"], user_id),
                    commit=True
                )
                
            return jsonify({"success": True, "message": "Registration completed successfully!"})
            
        return jsonify({"success": True, "message": "OTP verified successfully."})
        
    else:
        database.execute_query(
            "UPDATE otp_verification SET Attempts = %s WHERE OTP_ID = %s",
            (attempts, otp_record["OTP_ID"]), commit=True
        )
        remaining = 3 - attempts
        if remaining <= 0:
            database.execute_query(
                "UPDATE otp_verification SET Verification_Status = 'Failed' WHERE OTP_ID = %s",
                (otp_record["OTP_ID"],), commit=True
            )
            return jsonify({"success": False, "message": "OTP verification failed. Maximum attempts reached."}), 400
        return jsonify({"success": False, "message": f"Incorrect OTP code. {remaining} attempts remaining."}), 400

@employee_bp.route('/forgot-password', methods=['POST'])
def forgot_password():
    data = request.json
    email_or_id = data.get('email_or_id')
    if not email_or_id:
        return jsonify({"success": False, "message": "Employee ID or Email is required"}), 400
        
    auth = database.execute_query(
        "SELECT * FROM employee_auth WHERE Employee_ID = %s OR Email = %s",
        (email_or_id, email_or_id), fetch_one=True
    )
    if not auth:
        return jsonify({"success": False, "message": "Employee record not found"}), 404
        
    # Check OTP rate limits
    if check_otp_rate_limit(auth["Email"], 'Employee'):
        return jsonify({"success": False, "message": "Maximum 5 OTP requests per hour reached. Please try again later."}), 429
        
    # Generate and send OTP
    generate_and_save_otp(auth["Employee_ID"], 'Employee', auth["Email"], 'Forgot Password')
    return jsonify({
        "success": True,
        "message": "OTP has been sent to your registered email address.",
        "email": auth["Email"],
        "employee_id": auth["Employee_ID"]
    })

@employee_bp.route('/reset-password', methods=['POST'])
def reset_password():
    data = request.json
    user_id = data.get('user_id')
    otp_code = data.get('otp_code')
    new_password = data.get('new_password')
    confirm_password = data.get('confirm_password')
    
    if not all([user_id, otp_code, new_password, confirm_password]):
        return jsonify({"success": False, "message": "Missing required fields"}), 400
        
    if new_password != confirm_password:
        return jsonify({"success": False, "message": "Passwords do not match"}), 400
        
    if not is_password_strong(new_password):
        return jsonify({"success": False, "message": "Password must be at least 8 characters long, contain an uppercase letter, a lowercase letter, a number, and a special character."}), 400
        
    # Verify OTP was actually verified
    otp_record = database.execute_query(
        """SELECT * FROM otp_verification 
           WHERE User_ID = %s AND User_Type = 'Employee' AND OTP_Code = %s AND Purpose = 'Forgot Password' AND Verification_Status = 'Verified'
           ORDER BY OTP_ID DESC LIMIT 1""",
        (user_id, otp_code), fetch_one=True
    )
    if not otp_record:
        return jsonify({"success": False, "message": "Unauthorized password reset attempt. Verify OTP first."}), 401
        
    # Check new password != previous
    auth = database.execute_query("SELECT * FROM employee_auth WHERE Employee_ID = %s", (user_id,), fetch_one=True)
    if auth and check_password_bcrypt(auth["Password_Hash"], new_password):
        return jsonify({"success": False, "message": "New password cannot be the same as your previous password."}), 400
        
    hashed_pw = hash_password_bcrypt(new_password)
    now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    device = request.headers.get('User-Agent', 'Unknown Device')
    ip_address = request.remote_addr or '127.0.0.1'
    
    # Update auth
    database.execute_query(
        "UPDATE employee_auth SET Password_Hash = %s WHERE Employee_ID = %s",
        (hashed_pw, user_id), commit=True
    )
    
    # Update profile
    database.execute_query(
        "UPDATE employee_profiles SET Password = %s WHERE Employee_ID = %s",
        (hashed_pw, user_id), commit=True
    )
    
    # Log reset
    database.execute_query(
        """INSERT INTO password_reset_history (User_Type, User_ID, Reset_Time, Device, IP_Address)
           VALUES ('Employee', %s, %s, %s, %s)""",
        (user_id, now_str, device, ip_address), commit=True
    )
    
    # Invalidate OTP
    database.execute_query(
        "UPDATE otp_verification SET Verification_Status = 'Consumed' WHERE OTP_ID = %s",
        (otp_record["OTP_ID"],), commit=True
    )
    
    # Send email notification
    import email_service
    email_service.send_reset_confirmation_email(otp_record["Email"], 'Employee')
    # Clear lockouts
    reset_failed_logins(user_id, 'Employee')
    
    return jsonify({"success": True, "message": "Password reset successfully. You can now login with your new password."})

@employee_bp.route('/devices', methods=['GET'])
@token_required
def get_devices(current_user):
    devices = database.execute_query(
        "SELECT * FROM user_devices WHERE User_ID = %s ORDER BY Login_Time DESC LIMIT 10",
        (current_user['Employee_ID'],), fetch_all=True
    )
    formatted = []
    if devices:
        for d in devices:
            formatted.append({
                "Session_ID": d.get("Device_ID"),
                "Device": d.get("Device_Type"),
                "Device_Name": d.get("Device_Name"),
                "IP_Address": "Local", 
                "Login_Time": d.get("Login_Time"),
                "Last_Active": d.get("Last_Active") or d.get("Login_Time"),
                "Status": d.get("Status")
            })
    return jsonify({"success": True, "devices": formatted})

@employee_bp.route('/devices/rename', methods=['POST'])
@token_required
def rename_device(current_user):
    data = request.json
    device_id = data.get('session_id')
    new_name = data.get('new_name')
    database.execute_query(
        "UPDATE user_devices SET Device_Name = %s WHERE Device_ID = %s AND User_ID = %s",
        (new_name, device_id, current_user['Employee_ID']), commit=True
    )
    return jsonify({"success": True})

@employee_bp.route('/devices/logout', methods=['POST'])
@token_required
def logout_device(current_user):
    data = request.json
    device_id = data.get('session_id')
    
    database.execute_query(
        "UPDATE user_devices SET Status = 'Logged Out' WHERE Device_ID = %s AND User_ID = %s",
        (device_id, current_user['Employee_ID']), commit=True
    )
    return jsonify({"success": True})

@employee_bp.route('/sync/status', methods=['GET'])
@token_required
def get_sync_status(current_user):
    # This queries the local sqlite `sync_metadata` table to drive the dashboard
    stats = database.execute_query("""
        SELECT 
            SUM(CASE WHEN Sync_Status = 'Pending' AND Action = 'Upload' THEN 1 ELSE 0 END) as pending_uploads,
            SUM(CASE WHEN Sync_Status = 'Pending' AND Action = 'Download' THEN 1 ELSE 0 END) as pending_downloads,
            SUM(CASE WHEN Sync_Status = 'Failed' THEN 1 ELSE 0 END) as failed_records,
            SUM(CASE WHEN Sync_Status = 'Conflict' THEN 1 ELSE 0 END) as conflict_records,
            MAX(Last_Synced) as last_synced
        FROM sync_metadata
    """, fetch_one=True)
    
    from sync_worker import sync_worker
    
    return jsonify({
        "success": True,
        "status": {
            "internet_connected": True, # This would ideally be checked dynamically via a ping
            "last_synced": stats.get('last_synced') or 'Never',
            "pending_uploads": stats.get('pending_uploads') or 0,
            "pending_downloads": stats.get('pending_downloads') or 0,
            "failed_records": stats.get('failed_records') or 0,
            "conflict_records": stats.get('conflict_records') or 0,
            "daemon_status": 'Active' if sync_worker.running else 'Offline'
        }
    })

@employee_bp.route('/sync/trigger', methods=['POST'])
@token_required
def trigger_sync_now(current_user):
    from sync_worker import sync_worker
    sync_worker.trigger_sync() # push empty event to force cycle
    return jsonify({"success": True})

@employee_bp.route('/analytics', methods=['GET'])
@token_required
def get_analytics(current_user):
    from analytics_engine import generate_employee_analytics
    
    # Generate on demand and cache (free logic)
    emp_id = current_user['Employee_ID']
    analytics_data = generate_employee_analytics(emp_id)
    
    return jsonify({
        "success": True,
        "analytics": analytics_data
    })

@employee_bp.route('/notifications', methods=['GET'])
@token_required
def get_notifications(current_user):
    notifs = database.execute_query(
        "SELECT * FROM employee_notifications WHERE Employee_ID = %s ORDER BY Created_Time DESC LIMIT 20",
        (current_user['Employee_ID'],), fetch_all=True
    )
    return jsonify({"success": True, "notifications": notifs or []})

@employee_bp.route('/notifications/read', methods=['POST'])
@token_required
def mark_notification_read(current_user):
    data = request.json
    notif_id = data.get('notification_id')
    mark_all = data.get('mark_all')
    
    if mark_all:
        database.execute_query(
            "UPDATE employee_notifications SET Read_Status = 1 WHERE Employee_ID = %s",
            (current_user['Employee_ID'],), commit=True
        )
    elif notif_id:
        database.execute_query(
            "UPDATE employee_notifications SET Read_Status = 1 WHERE Notification_ID = %s AND Employee_ID = %s",
            (notif_id, current_user['Employee_ID']), commit=True
        )
    
    return jsonify({"success": True})

@employee_bp.route('/notices', methods=['GET'])
@token_required
def get_employee_notices(current_user):
    try:
        notices = database.execute_query(
            "SELECT * FROM notices ORDER BY Created_Time DESC",
            fetch_all=True
        )
        return jsonify({"success": True, "notices": notices if notices else []})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@employee_bp.route('/auth/logout', methods=['POST'])
def employee_logout():
    auth_header = request.headers.get('Authorization')
    if auth_header:
        try:
            token = auth_header.split(" ")[1]
            session = ACTIVE_SESSIONS.pop(token, None)
            if session:
                now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                database.execute_query(
                    """UPDATE employee_sessions SET Logout_Time = %s, Status = 'Logged Out'
                       WHERE Employee_ID = %s AND Logout_Time IS NULL ORDER BY Session_ID DESC LIMIT 1""",
                    (now_str, session["employee_id"]), commit=True
                )
                return jsonify({"success": True, "message": "Logged out successfully"})
        except Exception:
            pass
    return jsonify({"success": True, "message": "Session invalidated"})
