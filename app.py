import os
import base64
import time
import hashlib
from datetime import datetime, date, timedelta

import cv2
import numpy as np
import pandas as pd
import mediapipe as mp
import face_recognition

from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
import database
import backup_manager
import email_service
import employee_routes

app = Flask(__name__)
# Enable CORS for frontend cross-origin requests
CORS(app)

# Register Employee Panel routes
app.register_blueprint(employee_routes.employee_bp, url_prefix='/api/employee')

# ----------------- CONFIGURATION & STORAGE -----------------
DATASET_DIR = os.path.join(database.PERSISTENT_DIR, "Emp_img")
CAPTURE_DIR = os.path.join(database.PERSISTENT_DIR, "captured_attendance")
REPORTS_DIR = os.path.join(database.PERSISTENT_DIR, "reports")
LOG_DIR = os.path.join(database.PERSISTENT_DIR, "logs")
BACKUPS_DIR = os.path.join(database.PERSISTENT_DIR, "backups")

for d in [DATASET_DIR, CAPTURE_DIR, REPORTS_DIR, LOG_DIR, BACKUPS_DIR]:
    if not os.path.exists(d):
        os.makedirs(d)

# ----------------- MEDIAPIPE SETUP -----------------
import threading
mediapipe_lock = threading.Lock()

mp_hands = mp.solutions.hands
hands = mp_hands.Hands(min_detection_confidence=0.7, min_tracking_confidence=0.7)

mp_face_mesh = mp.solutions.face_mesh
face_mesh = mp_face_mesh.FaceMesh(
    max_num_faces=1, refine_landmarks=True,
    min_detection_confidence=0.5, min_tracking_confidence=0.5
)

LEFT_EYE = [362, 385, 387, 263, 373, 380]
RIGHT_EYE = [33, 160, 158, 133, 153, 144]
EAR_THRESHOLD = 0.24
BLINK_CONSECUTIVE_FRAMES = 1

def calculate_ear(eye_points, landmarks):
    pts = []
    for p in eye_points:
        lm = landmarks.landmark[p]
        # Use constant 640x480 scaling to isolate aspect ratio distortions
        pts.append((lm.x * 640, lm.y * 480))
    
    def dist(p1, p2):
        return np.linalg.norm(np.array(p1) - np.array(p2))
        
    vertical_1 = dist(pts[1], pts[5])
    vertical_2 = dist(pts[2], pts[4])
    horizontal = dist(pts[0], pts[3])
    
    if horizontal == 0: return 0
    return (vertical_1 + vertical_2) / (2.0 * horizontal)

# ----------------- GLOBAL CACHES -----------------
known_face_encodings = []
known_face_names = []
known_face_ids = []

# Tracks active verification session states: { session_id: { total_blinks, blink_counter, eye_closed, last_active } }
session_states = {}

def auto_import_existing_dataset():
    print("[BACKEND] Checking for existing face images in Emp_img directory...", flush=True)
    if not os.path.exists(DATASET_DIR):
        return
        
    emp_id_counter = 101
    
    # Get all currently registered IDs to avoid duplicates
    try:
        registered = database.execute_query("SELECT Employee_ID, Photo FROM employees", fetch_all=True)
        registered_photos = {r["Photo"].replace('\\', '/').lower() for r in registered if r.get("Photo")}
        registered_ids = {r["Employee_ID"] for r in registered}
    except Exception as e:
        print(f"[BACKEND ERROR] Failed to fetch registered list for sync: {e}", flush=True)
        return
        
    imported_count = 0
    
    for item in os.listdir(DATASET_DIR):
        item_path = os.path.join(DATASET_DIR, item)
        
        # 1. Handle directory
        if os.path.isdir(item_path):
            emp_name = item
            for img_name in os.listdir(item_path):
                if not img_name.lower().endswith(('.png', '.jpg', '.jpeg')):
                    continue
                img_path = os.path.join(item_path, img_name).replace('\\', '/')
                if img_path.lower() not in registered_photos:
                    while f"EMP{emp_id_counter}" in registered_ids:
                        emp_id_counter += 1
                    new_id = f"EMP{emp_id_counter}"
                    
                    try:
                        database.execute_query(
                            "INSERT INTO employees (Employee_ID, Name, Department, Email, Phone_no, Photo) VALUES (%s, %s, %s, %s, %s, %s)",
                            (new_id, emp_name, "General", "", "", img_path),
                            commit=True
                        )
                        registered_ids.add(new_id)
                        registered_photos.add(img_path.lower())
                        imported_count += 1
                    except Exception as e:
                        print(f"Error auto-importing {img_path}: {e}", flush=True)
                        
        # 2. Handle flat file
        elif os.path.isfile(item_path) and item.lower().endswith(('.png', '.jpg', '.jpeg')):
            emp_name = os.path.splitext(item)[0]
            img_path = item_path.replace('\\', '/')
            if img_path.lower() not in registered_photos:
                while f"EMP{emp_id_counter}" in registered_ids:
                    emp_id_counter += 1
                new_id = f"EMP{emp_id_counter}"
                
                try:
                    database.execute_query(
                        "INSERT INTO employees (Employee_ID, Name, Department, Email, Phone_no, Photo) VALUES (%s, %s, %s, %s, %s, %s)",
                        (new_id, emp_name, "General", "", "", img_path),
                        commit=True
                    )
                    registered_ids.add(new_id)
                    registered_photos.add(img_path.lower())
                    imported_count += 1
                except Exception as e:
                    print(f"Error auto-importing {img_path}: {e}", flush=True)
                    
    if imported_count > 0:
        print(f"[BACKEND] Auto-imported {imported_count} existing employee faces from dataset folder.", flush=True)

def load_employee_encodings():
    global known_face_encodings, known_face_names, known_face_ids
    
    # Sync existing images
    auto_import_existing_dataset()
    global known_face_encodings, known_face_names, known_face_ids
    print("[BACKEND] Loading employee face encodings from database...", flush=True)
    known_face_encodings.clear()
    known_face_names.clear()
    known_face_ids.clear()
    
    employees = database.execute_query("SELECT Employee_ID, Name, Photo FROM employees", fetch_all=True)
    for emp in employees:
        photo_path = emp.get("Photo")
        if photo_path and os.path.exists(photo_path):
            try:
                img = face_recognition.load_image_file(photo_path)
                encodings = face_recognition.face_encodings(img)
                if encodings:
                    known_face_encodings.append(encodings[0])
                    known_face_names.append(emp["Name"])
                    known_face_ids.append(emp["Employee_ID"])
                else:
                    print(f"Warning: No face found in profile picture for {emp['Name']} ({photo_path})", flush=True)
            except Exception as e:
                print(f"Error loading face encoding for {emp['Name']}: {e}", flush=True)
    print(f"[BACKEND] Loaded {len(known_face_encodings)} face encodings successfully.", flush=True)

# Initial load on start
database.init_db()
load_employee_encodings()

# Daily Absent Check Thread
def absent_check_loop():
    last_run_date = None
    while True:
        try:
            settings = database.execute_query("SELECT * FROM settings WHERE ID = 1", fetch_one=True)
            if settings and settings.get("Exit_Time"):
                exit_time_str = str(settings["Exit_Time"])
                now = datetime.now()
                current_date = now.strftime("%Y-%m-%d")
                
                parts = exit_time_str.split(':')
                if len(parts) >= 2:
                    exit_h, exit_m = int(parts[0]), int(parts[1])
                    exit_s = int(parts[2]) if len(parts) > 2 else 0
                    exit_dt = now.replace(hour=exit_h, minute=exit_m, second=exit_s)
                    
                    if now >= exit_dt and last_run_date != current_date:
                        print(f"[BACKEND] Running daily absent check for {current_date}...", flush=True)
                        
                        employees = database.execute_query("SELECT * FROM employees", fetch_all=True)
                        today_att = database.execute_query("SELECT Employee_ID FROM attendance WHERE Date = %s", (current_date,), fetch_all=True)
                        present_ids = {a["Employee_ID"] for a in today_att} if today_att else set()
                        
                        emails_enabled = bool(settings.get("Emails_Enabled"))
                        
                        for emp in employees:
                            emp_id = emp["Employee_ID"]
                            if emp_id not in present_ids:
                                # Mark absent
                                database.execute_query(
                                    "INSERT INTO attendance (Employee_ID, Name, Date, Time, Status) VALUES (%s, %s, %s, %s, %s)",
                                    (emp_id, emp["Name"], current_date, exit_time_str, "Absent"),
                                    commit=True
                                )
                                # Send email if enabled
                                if emails_enabled and emp.get("Email"):
                                    email_service.send_absent_email(emp_id, emp["Name"], emp["Email"], current_date)
                                    
                        last_run_date = current_date
                        print(f"[BACKEND] Absent check completed for {current_date}.", flush=True)
        except Exception as e:
            print(f"[BACKEND] Error in absent check loop: {e}", flush=True)
            
        time.sleep(60)

threading.Thread(target=absent_check_loop, daemon=True).start()

def is_office_closed():
    try:
        settings = database.execute_query("SELECT Entry_Time, Exit_Time FROM settings WHERE ID = 1", fetch_one=True)
        if settings:
            now = datetime.now()
            
            # Check Entry Time
            if settings.get("Entry_Time"):
                entry_time_str = str(settings["Entry_Time"])
                parts = entry_time_str.split(':')
                if len(parts) >= 2:
                    entry_dt = now.replace(hour=int(parts[0]), minute=int(parts[1]), second=int(parts[2]) if len(parts) > 2 else 0, microsecond=0)
                    if now < entry_dt:
                        return True
                        
            # Check Exit Time
            if settings.get("Exit_Time"):
                exit_time_str = str(settings["Exit_Time"])
                parts = exit_time_str.split(':')
                if len(parts) >= 2:
                    exit_dt = now.replace(hour=int(parts[0]), minute=int(parts[1]), second=int(parts[2]) if len(parts) > 2 else 0, microsecond=0)
                    if now >= exit_dt:
                        return True
    except Exception as e:
        print(f"[ERROR] is_office_closed check failed: {e}", flush=True)
    return False

# Cleanup thread or method for stale sessions
def clean_stale_sessions():
    now = time.time()
    stale_keys = [k for k, v in session_states.items() if now - v["last_active"] > 300]
    for k in stale_keys:
        del session_states[k]

# ----------------- REST API ENDPOINTS -----------------

@app.route("/api/settings", methods=["GET"])
def get_settings():
    settings = database.execute_query("SELECT * FROM settings WHERE ID = 1", fetch_one=True)
    if not settings:
        return jsonify({"Entry_Time": "09:00:00", "Exit_Time": "17:00:00", "Emails_Enabled": 0})
    return jsonify(settings)

@app.route("/api/settings", methods=["POST"])
def update_settings():
    try:
        data = request.json
        entry_time = data.get("Entry_Time", "09:00:00")
        exit_time = data.get("Exit_Time", "17:00:00")
        emails_enabled = 1 if data.get("Emails_Enabled") else 0
        
        database.execute_query(
            "UPDATE settings SET Entry_Time = %s, Exit_Time = %s, Emails_Enabled = %s WHERE ID = 1",
            (entry_time, exit_time, emails_enabled),
            commit=True
        )
        return jsonify({"success": True, "message": "Settings updated successfully."})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@app.route("/api/email-logs", methods=["GET"])
def get_email_logs():
    logs = database.execute_query(
        "SELECT email_logs.*, employees.Name as Employee_Name FROM email_logs LEFT JOIN employees ON email_logs.Employee_ID = employees.Employee_ID ORDER BY Sent_At DESC LIMIT 100", 
        fetch_all=True
    )
    return jsonify(logs if logs else [])

@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({
        "status": "ok",
        "database": "connected",
        "models": "loaded",
        "camera": "ready",
        "version": "1.0.0"
    })

@app.route("/api/register", methods=["POST"])
def register_employee():
    try:
        data = request.json
        emp_id = data.get("employee_id")
        name = data.get("name")
        dept = data.get("department")
        email = data.get("email")
        phone = data.get("phone")
        photo_b64 = data.get("photo") # base64 string
        
        if not emp_id or not name or not photo_b64:
            return jsonify({"success": False, "message": "Missing required fields (ID, Name, or Photo)"}), 400
            
        # Check duplicate ID
        existing = database.execute_query("SELECT * FROM employees WHERE Employee_ID = %s", (emp_id,), fetch_one=True)
        if existing:
            return jsonify({"success": False, "message": f"Employee ID {emp_id} is already registered"}), 400
            
        # Save photo
        photo_data = base64.b64decode(photo_b64.split(",")[1] if "," in photo_b64 else photo_b64)
        filename = f"{name.replace(' ', '_')}_{emp_id}.jpg"
        photo_path = os.path.join(DATASET_DIR, filename)
        
        with open(photo_path, "wb") as f:
            f.write(photo_data)
            
        # Validate that the uploaded photo actually contains a face
        try:
            test_img = face_recognition.load_image_file(photo_path)
            encs = face_recognition.face_encodings(test_img)
            if not encs:
                os.remove(photo_path)
                return jsonify({"success": False, "message": "No face detected in the registration photo. Please try again with clear face lighting."}), 400
        except Exception as e:
            if os.path.exists(photo_path):
                os.remove(photo_path)
            return jsonify({"success": False, "message": f"Failed to parse registration photo: {e}"}), 400
            
        # Insert database record
        database.execute_query(
            "INSERT INTO employees (Employee_ID, Name, Department, Email, Phone_no, Photo) VALUES (%s, %s, %s, %s, %s, %s)",
            (emp_id, name, dept, email, phone, photo_path.replace('\\', '/')),
            commit=True
        )
        
        # Update in-memory encodings
        global known_face_encodings, known_face_names, known_face_ids
        with mediapipe_lock:
            known_face_encodings.append(encs[0])
            known_face_names.append(name)
            known_face_ids.append(emp_id)
            
        # TRIGGER BACKUP
        backup_manager.trigger_backup()
        
        return jsonify({"success": True, "message": f"Employee {name} registered successfully."})
        
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@app.route("/api/users", methods=["GET"])
def get_users():
    users = database.execute_query("SELECT Employee_ID, Name, Department, Email, Phone_no, Photo FROM employees", fetch_all=True)
    return jsonify(users)

# ----------------- ADMIN LEAVE & MOVEMENT ROUTES -----------------
@app.route("/api/admin/leaves", methods=["GET"])
def admin_get_leaves():
    print("[API] GET /api/admin/leaves called", flush=True)
    try:
        leaves = database.execute_query(
            "SELECT l.*, e.Name as Employee_Name, e.Department FROM employee_leaves l LEFT JOIN employees e ON l.Employee_ID = e.Employee_ID ORDER BY l.Applied_Date DESC",
            fetch_all=True
        )
        print(f"[API] Returned {len(leaves) if leaves else 0} leave records", flush=True)
        return jsonify({"success": True, "leaves": leaves if leaves else []})
    except Exception as e:
        print(f"[ERROR] /api/admin/leaves failed: {e}", flush=True)
        return jsonify({"success": False, "message": str(e), "leaves": []}), 500

@app.route("/api/admin/leaves/update", methods=["POST"])
def admin_update_leave():
    try:
        data = request.json
        leave_id = data.get("leave_id")
        status = data.get("status")
        remarks = data.get("remarks", "")
        admin_username = data.get("admin", "Admin") # Ideally from token
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        database.execute_query(
            "UPDATE employee_leaves SET Status = %s, Admin_Remarks = %s, Approved_By = %s, Approved_Date = %s WHERE Leave_ID = %s",
            (status, remarks, admin_username, now, leave_id), commit=True
        )
        
        # TRIGGER BACKUP & SYNC
        backup_manager.trigger_backup()
        try:
            import sync_manager
            sync_manager.push_sync()
        except: pass
        
        return jsonify({"success": True, "message": f"Leave {status} successfully."})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@app.route("/api/admin/movements", methods=["GET"])
def admin_get_movements():
    # Fetch from movement_requests
    requests = database.execute_query(
        "SELECT m.*, e.Name as Employee_Name FROM movement_requests m LEFT JOIN employees e ON m.Employee_ID = e.Employee_ID ORDER BY m.Request_Time DESC",
        fetch_all=True
    )
    
    # Also fetch active office_movements
    active = database.execute_query(
        "SELECT o.*, e.Name as Employee_Name FROM office_movements o LEFT JOIN employees e ON o.Employee_ID = e.Employee_ID ORDER BY o.Date DESC, o.Exit_Time DESC LIMIT 100",
        fetch_all=True
    )
    
    return jsonify({"success": True, "requests": requests if requests else [], "active": active if active else []})

@app.route("/api/admin/movements/update", methods=["POST"])
def admin_update_movement():
    try:
        data = request.json
        request_id = data.get("request_id")
        status = data.get("status")
        remarks = data.get("remarks", "")
        admin_username = data.get("admin", "Admin")
        now_dt = datetime.now()
        now_str = now_dt.strftime("%Y-%m-%d %H:%M:%S")
        
        database.execute_query(
            "UPDATE movement_requests SET Approval_Status = %s, Admin_Remarks = %s, Approved_By = %s, Approved_Date = %s WHERE Request_ID = %s",
            (status, remarks, admin_username, now_str, request_id), commit=True
        )
        
        # If Approved, create an active office_movements record
        if status == "Approved":
            # get request details
            req = database.execute_query("SELECT * FROM movement_requests WHERE Request_ID = %s", (request_id,), fetch_one=True)
            if req:
                database.execute_query(
                    "INSERT INTO office_movements (Employee_ID, Date, Exit_Time, Reason, Status) VALUES (%s, %s, %s, %s, %s)",
                    (req["Employee_ID"], now_dt.strftime("%Y-%m-%d"), now_dt.strftime("%H:%M:%S"), req["Reason"], "Outside"),
                    commit=True
                )
        
        # TRIGGER BACKUP & SYNC
        backup_manager.trigger_backup()
        try:
            import sync_manager
            sync_manager.push_sync()
        except: pass
        
        return jsonify({"success": True, "message": f"Movement request {status}."})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


@app.route("/api/admin/movements/return", methods=["POST"])
def admin_mark_movement_returned():
    try:
        data = request.json
        movement_id = data.get("movement_id")
        
        now = datetime.now()
        time_str = now.strftime("%H:%M:%S")
        
        database.execute_query(
            "UPDATE office_movements SET Return_Time = %s, Status = 'Returned' WHERE Movement_ID = %s",
            (time_str, movement_id), commit=True
        )
        
        # TRIGGER BACKUP & SYNC
        import backup_manager
        backup_manager.trigger_backup()
        try:
            import sync_manager
            sync_manager.push_sync()
        except: pass
        
        return jsonify({"success": True, "message": "Movement marked as returned successfully."})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@app.route("/api/admin/sync/status", methods=["GET"])
def admin_sync_status():
    try:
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
                "internet_connected": True,
                "last_synced": (stats.get('last_synced') if stats else None) or 'Never',
                "pending_uploads": (stats.get('pending_uploads') if stats else 0) or 0,
                "pending_downloads": (stats.get('pending_downloads') if stats else 0) or 0,
                "failed_records": (stats.get('failed_records') if stats else 0) or 0,
                "conflict_records": (stats.get('conflict_records') if stats else 0) or 0,
                "daemon_status": 'Active' if sync_worker.running else 'Offline'
            }
        })
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@app.route("/api/admin/sync/trigger", methods=["POST"])
def admin_sync_trigger():
    try:
        from sync_worker import sync_worker
        sync_worker.trigger_sync()
        return jsonify({"success": True})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@app.route("/api/admin/devices", methods=["GET"])
def admin_get_devices():
    try:
        devices = database.execute_query(
            "SELECT * FROM user_devices ORDER BY Login_Time DESC LIMIT 50",
            fetch_all=True
        )
        formatted = []
        if devices:
            for d in devices:
                formatted.append({
                    "Session_ID": d.get("Device_ID"),
                    "Device": d.get("Device_Type"),
                    "Device_Name": d.get("Device_Name"),
                    "User_ID": d.get("User_ID"),
                    "IP_Address": "Local",
                    "Login_Time": d.get("Login_Time"),
                    "Last_Active": d.get("Last_Active") or d.get("Login_Time"),
                    "Status": d.get("Status")
                })
        return jsonify({"success": True, "devices": formatted})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@app.route("/api/admin/devices/rename", methods=["POST"])
def admin_rename_device():
    try:
        data = request.json
        session_id = data.get('session_id')
        new_name = data.get('new_name')
        database.execute_query(
            "UPDATE user_devices SET Device_Name = %s WHERE Device_ID = %s",
            (new_name, session_id), commit=True
        )
        return jsonify({"success": True})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@app.route("/api/admin/devices/logout", methods=["POST"])
def admin_logout_device():
    try:
        data = request.json
        session_id = data.get('session_id')
        database.execute_query(
            "UPDATE user_devices SET Status = 'Logged Out' WHERE Device_ID = %s",
            (session_id,), commit=True
        )
        return jsonify({"success": True})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@app.route("/api/admin/notices", methods=["GET"])
def admin_get_notices():
    try:
        notices = database.execute_query(
            "SELECT * FROM notices ORDER BY Created_Time DESC",
            fetch_all=True
        )
        return jsonify({"success": True, "notices": notices if notices else []})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@app.route("/api/admin/notices", methods=["POST"])
def admin_create_notice():
    try:
        data = request.json
        title = data.get("title")
        message = data.get("message")
        created_by = data.get("created_by", "Admin")
        
        if not title or not message:
            return jsonify({"success": False, "message": "Title and Message are required"}), 400
            
        database.execute_query(
            "INSERT INTO notices (Title, Message, Created_By) VALUES (%s, %s, %s)",
            (title, message, created_by),
            commit=True
        )
        
        # Trigger backup and sync
        backup_manager.trigger_backup()
        try:
            import sync_manager
            sync_manager.push_sync()
        except: pass
        
        return jsonify({"success": True, "message": "Notice published successfully."})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@app.route("/api/admin/notices/<int:notice_id>", methods=["DELETE"])
def admin_delete_notice(notice_id):
    try:
        database.execute_query(
            "DELETE FROM notices WHERE Notice_ID = %s",
            (notice_id,),
            commit=True
        )
        return jsonify({"success": True, "message": "Notice deleted successfully."})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@app.route("/api/photo", methods=["GET"])
def get_photo():
    path = request.args.get("path")
    if not path or not os.path.exists(path):
        return jsonify({"success": False, "message": "Photo not found"}), 404
    return send_file(path)

@app.route("/api/user/delete/<emp_id>", methods=["DELETE"])
def delete_user(emp_id):
    try:
        user = database.execute_query("SELECT Photo FROM employees WHERE Employee_ID = %s", (emp_id,), fetch_one=True)
        if not user:
            return jsonify({"success": False, "message": "User not found"}), 404
            
        # Delete photo file
        photo = user.get("Photo")
        if photo and os.path.exists(photo):
            try:
                os.remove(photo)
            except Exception as e:
                print(f"Error removing photo: {e}", flush=True)
                
        # Delete database entry
        database.execute_query("DELETE FROM employees WHERE Employee_ID = %s", (emp_id,), commit=True)
        
        # Update in-memory encodings instead of full reload
        global known_face_encodings, known_face_names, known_face_ids
        with mediapipe_lock:
            if emp_id in known_face_ids:
                idx = known_face_ids.index(emp_id)
                known_face_encodings.pop(idx)
                known_face_names.pop(idx)
                known_face_ids.pop(idx)
        return jsonify({"success": True, "message": "User deleted successfully."})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@app.route("/api/user/update/<old_emp_id>", methods=["PUT"])
def update_user(old_emp_id):
    try:
        data = request.json
        emp_id = data.get("employee_id")
        name = data.get("name")
        dept = data.get("department", "")
        email = data.get("email", "")
        phone = data.get("phone", "")
        photo_b64 = data.get("photo") # optional base64
        
        if not emp_id or not name:
            return jsonify({"success": False, "message": "Missing required fields (ID or Name)"}), 400
            
        user = database.execute_query("SELECT * FROM employees WHERE Employee_ID = %s", (old_emp_id,), fetch_one=True)
        if not user:
            return jsonify({"success": False, "message": "User not found"}), 404
            
        if emp_id != old_emp_id:
            existing = database.execute_query("SELECT * FROM employees WHERE Employee_ID = %s", (emp_id,), fetch_one=True)
            if existing:
                return jsonify({"success": False, "message": f"Employee ID {emp_id} is already taken"}), 400
                
        photo_path = user.get("Photo")
        new_enc = None
        
        if photo_b64 and photo_b64.startswith("data:image"):
            try:
                photo_data = base64.b64decode(photo_b64.split(",")[1])
                filename = f"{name.replace(' ', '_')}_{emp_id}.jpg"
                new_photo_path = os.path.join(DATASET_DIR, filename)
                
                with open(new_photo_path, "wb") as f:
                    f.write(photo_data)
                    
                test_img = face_recognition.load_image_file(new_photo_path)
                encs = face_recognition.face_encodings(test_img)
                if not encs:
                    os.remove(new_photo_path)
                    return jsonify({"success": False, "message": "No face detected in the new photo."}), 400
                new_enc = encs[0]
                    
                if photo_path and os.path.exists(photo_path) and photo_path != new_photo_path.replace('\\', '/'):
                    try:
                        os.remove(photo_path)
                    except Exception as e:
                        print(f"Failed to remove old photo: {e}", flush=True)
                        
                photo_path = new_photo_path.replace('\\', '/')
            except Exception as e:
                return jsonify({"success": False, "message": f"Failed to process new photo: {e}"}), 400
                
        database.execute_query(
            "UPDATE employees SET Employee_ID = %s, Name = %s, Department = %s, Email = %s, Phone_no = %s, Photo = %s WHERE Employee_ID = %s",
            (emp_id, name, dept, email, phone, photo_path, old_emp_id),
            commit=True
        )
        
        if emp_id != old_emp_id:
            database.execute_query("UPDATE attendance SET Employee_ID = %s, Name = %s WHERE Employee_ID = %s", (emp_id, name, old_emp_id), commit=True)
        else:
            database.execute_query("UPDATE attendance SET Name = %s WHERE Employee_ID = %s", (name, old_emp_id), commit=True)
            
        global known_face_encodings, known_face_names, known_face_ids
        with mediapipe_lock:
            if old_emp_id in known_face_ids:
                idx = known_face_ids.index(old_emp_id)
                known_face_names[idx] = name
                known_face_ids[idx] = emp_id
                if new_enc is not None:
                    known_face_encodings[idx] = new_enc
            elif new_enc is not None:
                known_face_encodings.append(new_enc)
                known_face_names.append(name)
                known_face_ids.append(emp_id)
                
        return jsonify({"success": True, "message": f"Employee {name} updated successfully."})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@app.route("/api/attendance/process-frame", methods=["POST"])
def process_frame():
    clean_stale_sessions()
    try:
        data = request.json
        frame_b64 = data.get("frame")
        session_id = data.get("session_id", "default")
        
        if not frame_b64:
            return jsonify({"error": "No frame data provided"}), 400
            
        # Decode image
        img_data = base64.b64decode(frame_b64.split(",")[1] if "," in frame_b64 else frame_b64)
        nparr = np.frombuffer(img_data, np.uint8)
        frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        if frame is None:
            return jsonify({"error": "Failed to decode frame"}), 400
            
        img_h, img_w, _ = frame.shape
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # 1. Initialize session variables if not exists
        if session_id not in session_states:
            session_states[session_id] = {
                "total_blinks": 0,
                "blink_counter": 0,
                "eye_closed": False,
                "last_active": time.time()
            }
        else:
            session_states[session_id]["last_active"] = time.time()
            
        sess = session_states[session_id]
        
        # 2. FACE RECOGNITION
        small_frame = cv2.resize(frame, (0, 0), fx=0.5, fy=0.5)
        rgb_small_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)
        
        face_locations = face_recognition.face_locations(rgb_small_frame)
        face_encodings = face_recognition.face_encodings(rgb_small_frame, face_locations)
        
        face_detected = len(face_locations) > 0
        if face_detected and is_office_closed():
            return jsonify({"error": "Office is closed"}), 400
        face_matched = False
        employee_name = "Unknown"
        employee_id = ""
        face_confidence = 0.0
        
        if len(face_locations) > 1:
            employee_name = "Multiple"
        elif len(face_encodings) > 0 and len(known_face_encodings) > 0:
            face_encoding = face_encodings[0]
            matches = face_recognition.compare_faces(known_face_encodings, face_encoding, tolerance=0.5)
            face_distances = face_recognition.face_distance(known_face_encodings, face_encoding)
            
            if len(face_distances) > 0:
                best_match_idx = np.argmin(face_distances)
                if matches[best_match_idx]:
                    face_matched = True
                    employee_name = known_face_names[best_match_idx]
                    employee_id = known_face_ids[best_match_idx]
                    
                    # Map distance 0.5 (max tolerance) -> 80% confidence
                    face_dist = face_distances[best_match_idx]
                    if face_dist <= 0.5:
                        face_confidence = round(100.0 - (face_dist * 40.0), 2)
                    else:
                        face_confidence = round(max(0.0, 80.0 - ((face_dist - 0.5) * 160.0)), 2)
                    
        if face_detected:
            print("[INFO] Face Detected", flush=True)
            print(f"[INFO] Face Match = {face_confidence}%", flush=True)
            
        # 3. EYE BLINK DETECTION & 4. GESTURE VERIFICATION (HANDS) - Thread-Safe
        with mediapipe_lock:
            fm_results = face_mesh.process(rgb_frame)
            hand_results = hands.process(rgb_frame)
            
        eye_status = "Eyes Open"
        
        if fm_results.multi_face_landmarks:
            face_landmarks = fm_results.multi_face_landmarks[0]
            left_ear = calculate_ear(LEFT_EYE, face_landmarks)
            right_ear = calculate_ear(RIGHT_EYE, face_landmarks)
            ear = (left_ear + right_ear) / 2.0
            
            if ear < EAR_THRESHOLD:
                sess["blink_counter"] += 1
                sess["eye_closed"] = True
                eye_status = "Eyes Closed"
            else:
                if sess["eye_closed"]:
                    if sess["blink_counter"] >= BLINK_CONSECUTIVE_FRAMES:
                        sess["total_blinks"] += 1
                        eye_status = "Blink Detected"
                    else:
                        eye_status = "Eyes Open"
                    sess["eye_closed"] = False
                    sess["blink_counter"] = 0
                else:
                    eye_status = "Eyes Open"
        else:
            sess["eye_closed"] = False
            sess["blink_counter"] = 0
            
        blink_verified = (sess["total_blinks"] >= 1)
        if blink_verified:
            print("[INFO] Blink Verified", flush=True)
        
        finger_count = 0
        hand_detected = "No"
        hand_landmarks_list = []
        
        if hand_results.multi_hand_landmarks:
            hand_detected = "Yes"
            print("[INFO] Hand Detected", flush=True)
            for hand_idx, hand_landmarks in enumerate(hand_results.multi_hand_landmarks):
                # Collect landmarks
                landmarks_data = []
                for lm in hand_landmarks.landmark:
                    landmarks_data.append({"x": lm.x, "y": lm.y})
                hand_landmarks_list.append(landmarks_data)
                
                lm = hand_landmarks.landmark
                fingers = []
                tip_ids = [4, 8, 12, 16, 20]
                
                # Thumb check based on knuckle orientation
                if lm[5].x > lm[17].x:
                    thumb_open = lm[tip_ids[0]].x > lm[tip_ids[0] - 1].x
                else:
                    thumb_open = lm[tip_ids[0]].x < lm[tip_ids[0] - 1].x
                
                if thumb_open:
                    fingers.append(1)
                else:
                    fingers.append(0)
                    
                # Other 4 fingers
                for id in range(1, 5):
                    if lm[tip_ids[id]].y < lm[tip_ids[id] - 2].y:
                        fingers.append(1)
                    else:
                        fingers.append(0)
                        
                count_for_this_hand = fingers.count(1)
                if count_for_this_hand > finger_count:
                    finger_count = count_for_this_hand
                    
            print(f"[INFO] Finger Count = {finger_count}", flush=True)
                
        fingers_verified = (finger_count == 5)
        
        # 5. REMOVED ALREADY MARKED BLOCK (Multiple scans allowed)
        already_marked = False
                
        return jsonify({
            "face_detected": face_detected,
            "face_matched": face_matched,
            "employee_name": employee_name,
            "employee_id": employee_id,
            "face_confidence": face_confidence,
            "eye_status": eye_status,
            "blink_count": sess["total_blinks"],
            "blink_verified": blink_verified,
            "hand_detected": hand_detected,
            "finger_count": finger_count,
            "fingers_verified": fingers_verified,
            "already_marked": already_marked,
            "hand_landmarks": hand_landmarks_list,
            "multiple_faces": (len(face_locations) > 1)
        })
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/attendance/record", methods=["POST"])
def record_attendance():
    if is_office_closed():
        return jsonify({"success": False, "message": "Office is closed"}), 400
    try:
        data = request.json
        emp_id = data.get("employee_id")
        name = data.get("name")
        frame_b64 = data.get("frame")
        
        if not emp_id or not name or not frame_b64:
            return jsonify({"success": False, "message": "Missing required fields"}), 400
            
        today_str = date.today().strftime("%Y-%m-%d")
        
        # 1. Check if Employee is Currently Outside on an Approved Movement
        active_movement = database.execute_query(
            "SELECT Movement_ID FROM office_movements WHERE Employee_ID = %s AND Date = %s AND Status = 'Outside' ORDER BY Exit_Time DESC LIMIT 1",
            (emp_id, today_str),
            fetch_one=True
        )
        
        now = datetime.now()
        time_str = now.strftime("%H:%M:%S")
        timestamp = now.strftime("%Y%m%d_%H%M%S")
        
        status = "IN"
        
        if active_movement:
            status = "IN_RETURN"
            # Update the movement record
            database.execute_query(
                "UPDATE office_movements SET Return_Time = %s, Status = 'Returned' WHERE Movement_ID = %s",
                (time_str, active_movement['Movement_ID']),
                commit=True
            )
        else:
            # 2. Regular Attendance (Toggle IN/OUT)
            last_record = database.execute_query(
                "SELECT Status FROM attendance WHERE Employee_ID = %s AND Date = %s ORDER BY Time DESC LIMIT 1",
                (emp_id, today_str),
                fetch_one=True
            )
            
            if last_record:
                last_status = last_record['Status']
                if last_status in ['IN', 'Present', 'IN_RETURN']:
                    status = "OUT"
                elif last_status == 'OUT':
                    status = "IN"
            else:
                status = "IN"

        # Save snapshot
        img_data = base64.b64decode(frame_b64.split(",")[1] if "," in frame_b64 else frame_b64)
        emp_folder = os.path.join(CAPTURE_DIR, name.replace(" ", "_"))
        if not os.path.exists(emp_folder):
            os.makedirs(emp_folder)
            
        filename = f"{name.replace(' ', '_')}_{timestamp}.jpg"
        filepath = os.path.join(emp_folder, filename)
        
        with open(filepath, "wb") as f:
            f.write(img_data)
            
        # Record in database (Never overwrite previous)
        database.execute_query(
            "INSERT INTO attendance (Employee_ID, Name, Date, Time, Status, Captured_Image) VALUES (%s, %s, %s, %s, %s, %s)",
            (emp_id, name, today_str, time_str, status, filepath.replace('\\', '/')),
            commit=True
        )
        
        # TRIGGER SYNC
        try:
            import sync_manager
            sync_manager.push_sync()
        except: pass
        
        # Check settings for email
        settings = database.execute_query("SELECT Emails_Enabled FROM settings WHERE ID = 1", fetch_one=True)
        if settings and settings.get("Emails_Enabled"):
            emp_data = database.execute_query("SELECT Email FROM employees WHERE Employee_ID = %s", (emp_id,), fetch_one=True)
            if emp_data and emp_data.get("Email"):
                email_service.send_present_email(emp_id, name, emp_data["Email"], time_str, today_str)

        print(f"[INFO] Attendance Saved Successfully for {name}", flush=True)
        return jsonify({"success": True, "message": f"Attendance recorded successfully for {name}."})
        
    except Exception as e:
        print(f"[ERROR] Failed to save attendance: {e}", flush=True)
        return jsonify({"success": False, "message": str(e)}), 500

@app.route("/api/attendance/reset-session", methods=["POST"])
def reset_session():
    data = request.json
    session_id = data.get("session_id")
    if session_id in session_states:
        session_states[session_id] = {
            "total_blinks": 0,
            "blink_counter": 0,
            "eye_closed": False,
            "last_active": time.time()
        }
    return jsonify({"success": True})

# ----------------- ADMIN DASHBOARD ENDPOINTS -----------------

# ----------------- ADMIN SECURITY & OTP HELPERS -----------------
import random
import re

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

def check_admin_lockout(user_id):
    tracking = database.execute_query(
        "SELECT * FROM login_security_tracking WHERE User_ID = %s AND User_Type = 'Admin'",
        (user_id,), fetch_one=True
    )
    if tracking and tracking.get("Locked_Until"):
        locked_until_str = tracking["Locked_Until"]
        try:
            locked_until = datetime.strptime(locked_until_str.split(".")[0], "%Y-%m-%d %H:%M:%S")
            now = datetime.now()
            if now < locked_until:
                remaining_sec = (locked_until - now).total_seconds()
                return True, int(remaining_sec // 60) + 1
        except Exception as e:
            print(f"[SECURITY] Admin lockout parsing error: {e}", flush=True)
    return False, 0

def record_failed_admin_login(user_id):
    tracking = database.execute_query(
        "SELECT * FROM login_security_tracking WHERE User_ID = %s AND User_Type = 'Admin'",
        (user_id,), fetch_one=True
    )
    now = datetime.now()
    if not tracking:
        database.execute_query(
            "INSERT INTO login_security_tracking (User_Type, User_ID, Failed_Attempts, Locked_Until) VALUES ('Admin', %s, 1, NULL)",
            (user_id,), commit=True
        )
        return False, 1
    else:
        attempts = tracking["Failed_Attempts"] + 1
        if attempts >= 3:
            locked_until = (now + timedelta(minutes=15)).strftime("%Y-%m-%d %H:%M:%S")
            database.execute_query(
                "UPDATE login_security_tracking SET Failed_Attempts = %s, Locked_Until = %s WHERE User_ID = %s AND User_Type = 'Admin'",
                (attempts, locked_until, user_id), commit=True
            )
            return True, 15
        else:
            database.execute_query(
                "UPDATE login_security_tracking SET Failed_Attempts = %s WHERE User_ID = %s AND User_Type = 'Admin'",
                (attempts, user_id), commit=True
            )
            return False, attempts

def reset_failed_admin_logins(user_id):
    database.execute_query(
        "UPDATE login_security_tracking SET Failed_Attempts = 0, Locked_Until = NULL WHERE User_ID = %s AND User_Type = 'Admin'",
        (user_id,), commit=True
    )

def check_admin_otp_rate_limit(email):
    one_hour_ago = (datetime.now() - timedelta(hours=1)).strftime("%Y-%m-%d %H:%M:%S")
    count_row = database.execute_query(
        "SELECT COUNT(*) as count FROM otp_verification WHERE Email = %s AND User_Type = 'Admin' AND Created_Time > %s",
        (email, one_hour_ago), fetch_one=True
    )
    if count_row and count_row["count"] >= 5:
        return True
    return False

def generate_and_save_admin_otp(user_id, email, purpose):
    database.execute_query(
        "UPDATE otp_verification SET Verification_Status = 'Expired' WHERE User_ID = %s AND User_Type = 'Admin' AND Purpose = %s AND Verification_Status = 'Pending'",
        (user_id, purpose), commit=True
    )
    
    otp_code = "".join([str(random.randint(0, 9)) for _ in range(6)])
    now = datetime.now()
    expiry = now + timedelta(minutes=5)
    
    database.execute_query(
        """INSERT INTO otp_verification (User_Type, User_ID, Email, OTP_Code, Purpose, Attempts, Created_Time, Expiry_Time, Verification_Status)
           VALUES ('Admin', %s, %s, %s, %s, 0, %s, %s, 'Pending')""",
        (user_id, email, otp_code, purpose, now.strftime("%Y-%m-%d %H:%M:%S"), expiry.strftime("%Y-%m-%d %H:%M:%S")),
        commit=True
    )
    
    import email_service
    email_service.send_otp_email(email, otp_code, purpose)
    return otp_code


@app.route("/api/admin/login", methods=["POST"])
def admin_login():
    data = request.json
    username = data.get("username")
    password = data.get("password")
    
    if not username or not password:
        return jsonify({"success": False, "message": "Missing username or password"}), 400
        
    is_locked, mins_left = check_admin_lockout(username)
    if is_locked:
        return jsonify({"success": False, "message": f"Account locked due to multiple failed attempts. Try again in {mins_left} minutes."}), 403
        
    admin = database.execute_query("SELECT * FROM admins WHERE Username = %s", (username,), fetch_one=True)
    if not admin:
        is_lock_triggered, attempt_count = record_failed_admin_login(username)
        if is_lock_triggered:
            return jsonify({"success": False, "message": "Account locked due to 3 failed attempts. Locked for 15 minutes."}), 403
        return jsonify({"success": False, "message": "Invalid username or password"}), 401
        
    hashed_pw = hashlib.sha256(password.encode()).hexdigest()
    if hashed_pw == admin["Password"]:
        reset_failed_admin_logins(username)
        return jsonify({"success": True, "username": username, "role": admin.get("Role", "admin")})
        
    is_lock_triggered, attempt_count = record_failed_admin_login(username)
    if is_lock_triggered:
        return jsonify({"success": False, "message": "Account locked due to 3 failed attempts. Locked for 15 minutes."}), 403
    return jsonify({"success": False, "message": f"Invalid username or password. Attempt {attempt_count}/3."}), 401


@app.route("/api/admin/forgot-password", methods=["POST"])
def admin_forgot_password():
    data = request.json
    email = data.get("email")
    
    if not email:
        return jsonify({"success": False, "message": "Admin email is required"}), 400
        
    admin = database.execute_query("SELECT * FROM admins WHERE Username = %s", (email,), fetch_one=True)
    if not admin:
        return jsonify({"success": False, "message": "Admin email not found"}), 404
        
    if check_admin_otp_rate_limit(email):
        return jsonify({"success": False, "message": "Maximum 5 OTP requests per hour reached. Please try again later."}), 429
        
    generate_and_save_admin_otp(email, email, 'Forgot Password')
    return jsonify({"success": True, "message": "OTP has been sent to your registered email address.", "email": email})


@app.route("/api/admin/send-otp", methods=["POST"])
def admin_send_otp():
    data = request.json
    email = data.get("email")
    purpose = data.get("purpose", "Forgot Password")
    
    if not email:
        return jsonify({"success": False, "message": "Email is required"}), 400
        
    if check_admin_otp_rate_limit(email):
        return jsonify({"success": False, "message": "Maximum 5 OTP requests per hour reached. Please try again later."}), 429
        
    generate_and_save_admin_otp(email, email, purpose)
    return jsonify({"success": True, "message": "OTP has been sent to your email address."})


@app.route("/api/admin/verify-otp", methods=["POST"])
def admin_verify_otp():
    data = request.json
    email = data.get("email")
    otp_code = data.get("otp_code")
    purpose = data.get("purpose", "Forgot Password")
    
    if not email or not otp_code:
        return jsonify({"success": False, "message": "Email and OTP code are required"}), 400
        
    otp_record = database.execute_query(
        "SELECT * FROM otp_verification WHERE User_ID = %s AND User_Type = 'Admin' AND Purpose = %s AND Verification_Status = 'Pending' ORDER BY OTP_ID DESC LIMIT 1",
        (email, purpose), fetch_one=True
    )
    
    if not otp_record:
        return jsonify({"success": False, "message": "No active OTP found. Please request a new one."}), 404
        
    # Check expiry
    expiry_str = otp_record["Expiry_Time"]
    try:
        expiry = datetime.strptime(expiry_str.split(".")[0], "%Y-%m-%d %H:%M:%S")
        if datetime.now() > expiry:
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


@app.route("/api/admin/reset-password", methods=["POST"])
def admin_reset_password():
    data = request.json
    email = data.get("email")
    otp_code = data.get("otp_code")
    new_password = data.get("new_password")
    confirm_password = data.get("confirm_password")
    
    if not all([email, otp_code, new_password, confirm_password]):
        return jsonify({"success": False, "message": "Missing required fields"}), 400
        
    if new_password != confirm_password:
        return jsonify({"success": False, "message": "Passwords do not match"}), 400
        
    if not is_password_strong(new_password):
        return jsonify({"success": False, "message": "Password must be at least 8 characters long, contain an uppercase letter, a lowercase letter, a number, and a special character."}), 400
        
    # Verify OTP was verified
    otp_record = database.execute_query(
        """SELECT * FROM otp_verification 
           WHERE User_ID = %s AND User_Type = 'Admin' AND OTP_Code = %s AND Purpose = 'Forgot Password' AND Verification_Status = 'Verified'
           ORDER BY OTP_ID DESC LIMIT 1""",
        (email, otp_code), fetch_one=True
    )
    if not otp_record:
        return jsonify({"success": False, "message": "Unauthorized password reset attempt. Verify OTP first."}), 401
        
    # Check new password != previous
    admin = database.execute_query("SELECT * FROM admins WHERE Username = %s", (email,), fetch_one=True)
    if admin:
        hashed_new = hashlib.sha256(new_password.encode()).hexdigest()
        if hashed_new == admin["Password"]:
            return jsonify({"success": False, "message": "New password cannot be the same as your previous password."}), 400
            
    hashed_pw = hashlib.sha256(new_password.encode()).hexdigest()
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    device = request.headers.get('User-Agent', 'Unknown Device')
    ip_address = request.remote_addr or '127.0.0.1'
    
    # Update admin password
    database.execute_query(
        "UPDATE admins SET Password = %s WHERE Username = %s",
        (hashed_pw, email), commit=True
    )
    
    # Log reset
    database.execute_query(
        """INSERT INTO password_reset_history (User_Type, User_ID, Reset_Time, Device, IP_Address)
           VALUES ('Admin', %s, %s, %s, %s)""",
        (email, now_str, device, ip_address), commit=True
    )
    
    # Invalidate OTP
    database.execute_query(
        "UPDATE otp_verification SET Verification_Status = 'Consumed' WHERE OTP_ID = %s",
        (otp_record["OTP_ID"],), commit=True
    )
    
    # Send email notification
    import email_service
    email_service.send_reset_confirmation_email(email, 'Admin')
    
    return jsonify({"success": True, "message": "Admin password reset successfully!"})

@app.route("/api/admin/register", methods=["POST"])
def admin_register():
    data = request.json
    username = data.get("username")
    password = data.get("password")
    
    if not username or not password:
        return jsonify({"success": False, "message": "Missing email/username or password"}), 400
        
    # Check if admin already exists
    existing = database.execute_query("SELECT * FROM admins WHERE Username = %s", (username,), fetch_one=True)
    if existing:
        return jsonify({"success": False, "message": "Admin user/email already registered"}), 409
        
    hashed_pw = hashlib.sha256(password.encode()).hexdigest()
    try:
        database.execute_query(
            "INSERT INTO admins (Username, Password, Role) VALUES (%s, %s, %s)",
            (username, hashed_pw, "admin"),
            commit=True
        )
        return jsonify({"success": True, "message": "Admin registered successfully!"})
    except Exception as e:
        return jsonify({"success": False, "message": f"Registration failed: {str(e)}"}), 500

@app.route("/api/admin/update", methods=["POST"])
def admin_update():
    data = request.json
    current_username = data.get("current_username")
    new_username = data.get("new_username")
    new_password = data.get("new_password")
    
    if not current_username or not new_username:
        return jsonify({"success": False, "message": "Missing username details"}), 400
        
    # Check if new username exists and is not current
    if current_username != new_username:
        existing = database.execute_query("SELECT * FROM admins WHERE Username = %s", (new_username,), fetch_one=True)
        if existing:
            return jsonify({"success": False, "message": "New email/username is already in use"}), 409
            
    try:
        if new_password:
            hashed_pw = hashlib.sha256(new_password.encode()).hexdigest()
            database.execute_query(
                "UPDATE admins SET Username = %s, Password = %s WHERE Username = %s",
                (new_username, hashed_pw, current_username),
                commit=True
            )
        else:
            database.execute_query(
                "UPDATE admins SET Username = %s WHERE Username = %s",
                (new_username, current_username),
                commit=True
            )
        return jsonify({"success": True, "message": "Credentials updated successfully!"})
    except Exception as e:
        return jsonify({"success": False, "message": f"Update failed: {str(e)}"}), 500

@app.route("/api/admin/dashboard-stats", methods=["GET"])
def get_dashboard_stats():
    # Employees count
    total_emp_row = database.execute_query("SELECT COUNT(*) as count FROM employees", fetch_one=True)
    total_employees = total_emp_row["count"] if total_emp_row else 0
    
    # Marked today (Present)
    today_str = date.today().strftime("%Y-%m-%d")
    present_row = database.execute_query("SELECT COUNT(*) as count FROM attendance WHERE Date = %s AND Status = 'Present'", (today_str,), fetch_one=True)
    marked_today = present_row["count"] if present_row else 0
    
    absent_row = database.execute_query("SELECT COUNT(*) as count FROM attendance WHERE Date = %s AND Status = 'Absent'", (today_str,), fetch_one=True)
    absent_marked = absent_row["count"] if absent_row else 0
    
    # Total absent is marked Absent + anyone who hasn't been marked yet
    absent_today = max(0, total_employees - marked_today)
    
    # Also fetch settings for dashboard
    settings = database.execute_query("SELECT Entry_Time, Exit_Time FROM settings WHERE ID = 1", fetch_one=True)
    entry_time = str(settings["Entry_Time"]) if settings and settings.get("Entry_Time") else "09:00:00"
    exit_time = str(settings["Exit_Time"]) if settings and settings.get("Exit_Time") else "17:00:00"
    
    return jsonify({
        "total_employees": total_employees,
        "marked_today": marked_today,
        "absent_today": absent_today,
        "entry_time": entry_time,
        "exit_time": exit_time
    })

@app.route("/api/admin/records", methods=["GET"])
def get_attendance_records():
    name = request.args.get("name", "")
    emp_id = request.args.get("emp_id", "")
    date_val = request.args.get("date", "")
    
    query = "SELECT ID, Employee_ID, Name, Date, Time, Status, Captured_Image FROM attendance WHERE 1=1"
    params = []
    
    if name:
        query += " AND Name LIKE %s"
        params.append(f"%{name}%")
    if emp_id:
        query += " AND Employee_ID = %s"
        params.append(emp_id)
    if date_val:
        query += " AND Date = %s"
        params.append(date_val)
        
    query += " ORDER BY Date DESC, Time DESC"
    records = database.execute_query(query, params, fetch_all=True)
    
    # Format date/time objects to string for JSON serialization
    for r in records:
        if isinstance(r["Date"], (date, datetime)):
            r["Date"] = r["Date"].strftime("%Y-%m-%d")
        if hasattr(r["Time"], "strftime"):
            r["Time"] = r["Time"].strftime("%H:%M:%S")
        elif isinstance(r["Time"], str):
            pass
        else:
            r["Time"] = str(r["Time"])
            
    return jsonify(records)

@app.route("/api/admin/analytics", methods=["GET"])
def get_analytics():
    # 1. Weekly Trends (Last 7 days attendance)
    # Group by Date, count Present
    trend_rows = database.execute_query(
        "SELECT Date, COUNT(Employee_ID) as present_count FROM attendance GROUP BY Date ORDER BY Date DESC LIMIT 7",
        fetch_all=True
    )
    trends = []
    for r in reversed(trend_rows):
        d_val = r["Date"]
        d_str = d_val.strftime("%Y-%m-%d") if isinstance(d_val, (date, datetime)) else str(d_val)
        trends.append({"date": d_str, "present": r["present_count"]})
        
    # 2. Present vs Absent (Today)
    stats = get_dashboard_stats().json
    pie_chart = [
        {"name": "Present", "value": stats["marked_today"]},
        {"name": "Absent", "value": stats["absent_today"]}
    ]
    
    # 3. Department distribution
    dept_rows = database.execute_query(
        "SELECT e.Department, COUNT(a.Employee_ID) as count FROM employees e JOIN attendance a ON e.Employee_ID = a.Employee_ID GROUP BY e.Department",
        fetch_all=True
    )
    depts = [{"department": r.get("Department") or "General", "count": r["count"]} for r in dept_rows]
    
    return jsonify({
        "weekly_trends": trends,
        "present_absent": pie_chart,
        "department_distribution": depts
    })

# ----------------- REPORT GENERATION ENDPOINTS -----------------

@app.route("/api/reports/download", methods=["GET"])
def download_report():
    rep_format = request.args.get("format", "csv").lower()
    date_val = request.args.get("date", "")
    dept = request.args.get("department", "")
    
    query = """
    SELECT a.Employee_ID, a.Name, e.Department, a.Date, a.Time, a.Status 
    FROM attendance a 
    LEFT JOIN employees e ON a.Employee_ID = e.Employee_ID 
    WHERE 1=1
    """
    params = []
    if date_val:
        query += " AND a.Date = %s"
        params.append(date_val)
    if dept:
        query += " AND e.Department = %s"
        params.append(dept)
        
    records = database.execute_query(query, params, fetch_all=True)
    
    # Standardize types
    for r in records:
        if isinstance(r["Date"], (date, datetime)):
            r["Date"] = r["Date"].strftime("%Y-%m-%d")
        if hasattr(r["Time"], "strftime"):
            r["Time"] = r["Time"].strftime("%H:%M:%S")
        else:
            r["Time"] = str(r["Time"])
            
    df = pd.DataFrame(records)
    if df.empty:
        df = pd.DataFrame(columns=["Employee_ID", "Name", "Department", "Date", "Time", "Status"])
        
    if rep_format == "csv":
        csv_path = os.path.join(REPORTS_DIR, "attendance_report.csv")
        df.to_csv(csv_path, index=False)
        return send_file(csv_path, as_attachment=True, download_name=f"attendance_report_{date_val or 'all'}.csv")
        
    elif rep_format == "excel":
        xlsx_path = os.path.join(REPORTS_DIR, "attendance_report.xlsx")
        df.to_excel(xlsx_path, index=False, engine="openpyxl")
        return send_file(xlsx_path, as_attachment=True, download_name=f"attendance_report_{date_val or 'all'}.xlsx")
        
    elif rep_format == "pdf":
        pdf_path = os.path.join(REPORTS_DIR, "attendance_report.pdf")
        doc = SimpleDocTemplate(pdf_path, pagesize=letter)
        styles = getSampleStyleSheet()
        
        title_style = ParagraphStyle(
            'ReportTitle',
            parent=styles['Heading1'],
            fontSize=18,
            textColor=colors.HexColor('#1f2937'),
            alignment=1, # Center
            spaceAfter=15
        )
        
        elements = []
        elements.append(Paragraph("Smart Attendance System - Report", title_style))
        elements.append(Paragraph(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", styles['Normal']))
        elements.append(Paragraph(f"Filter Date: {date_val or 'All Date'} | Department: {dept or 'All'}", styles['Normal']))
        elements.append(Spacer(1, 15))
        
        # PDF Table data
        data_table = [["ID", "Name", "Department", "Date", "Time", "Status"]]
        for _, row in df.iterrows():
            data_table.append([
                str(row["Employee_ID"]),
                str(row["Name"]),
                str(row["Department"]),
                str(row["Date"]),
                str(row["Time"]),
                str(row["Status"])
            ])
            
        t = Table(data_table)
        t.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#4f46e5')),
            ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
            ('ALIGN', (0,0), (-1,-1), 'CENTER'),
            ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
            ('BOTTOMPADDING', (0,0), (-1,0), 8),
            ('BACKGROUND', (0,1), (-1,-1), colors.HexColor('#f3f4f6')),
            ('GRID', (0,0), (-1,-1), 1, colors.HexColor('#d1d5db')),
            ('FONTSIZE', (0,0), (-1,-1), 9),
            ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#f9fafb')])
        ]))
        
        elements.append(t)
        doc.build(elements)
        return send_file(pdf_path, as_attachment=True, download_name=f"attendance_report_{date_val or 'all'}.pdf")
        
    return jsonify({"error": "Invalid format requested"}), 400

if __name__ == "__main__":
    import os
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=5000)
    args = parser.parse_args()
    
    port = args.port
    print(f"Starting server on port {port}", flush=True)
    
    # --- PHASE 3: SMART STARTUP RECOVERY ---
    import database
    import backup_manager
    
    # Check if the persistent database exists
    if not os.path.exists(database.SQLITE_FILE):
        print(f"[STARTUP] Persistent database not found at {database.SQLITE_FILE}")
        print("[STARTUP] Attempting Cloud Snapshot Recovery...")
        # Try to restore
        restored = backup_manager.restore_snapshot()
        if restored:
            print("[STARTUP] Recovery successful. Starting normally.")
        else:
            print("[STARTUP] No backup found or recovery failed. Creating fresh database.")
            # Database initialization will happen automatically upon first connection
    else:
        print(f"[STARTUP] Persistent database found at {database.SQLITE_FILE}. Starting normally.")
    
    # Start background Cloud Synchronization Engine
    try:
        from sync_worker import sync_worker
        sync_worker.start()
    except Exception as e:
        print(f"[STARTUP] Sync Worker error: {e}")

    # Load encodings once more before running the server
    load_employee_encodings()
    app.run(host="127.0.0.1", port=port, debug=False)
