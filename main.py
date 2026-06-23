import os
import sys
from datetime import datetime

# ----------------- 1. CONFIGURATION & SETUP -----------------
DATASET_DIR = "Emp_img"
CAPTURE_DIR = "captured_attendance"
LOG_DIR = "logs"
ATTENDANCE_FILE = "attendance.csv"
LOG_FILE = os.path.join(LOG_DIR, f"log_{datetime.now().strftime('%Y%m%d')}.txt")

for d in [DATASET_DIR, CAPTURE_DIR, LOG_DIR]:
    if not os.path.exists(d):
        os.makedirs(d)

# Setup Console Redirection to log file
class TeeStream:
    def __init__(self, original_stream, file_path):
        self.original_stream = original_stream
        self.file = open(file_path, "a", encoding="utf-8")

    def write(self, data):
        if self.original_stream:
            self.original_stream.write(data)
            self.original_stream.flush()
        self.file.write(data)
        self.file.flush()

    def flush(self):
        if self.original_stream:
            self.original_stream.flush()
        self.file.flush()

console_log_path = os.path.join(LOG_DIR, "console_output.txt")
sys.stdout = TeeStream(sys.stdout, console_log_path)
sys.stderr = TeeStream(sys.stderr, console_log_path)

print("\n--- Starting Smart Attendance System ---", flush=True)
print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", flush=True)
print("Importing core modules...", flush=True)

import cv2
import mediapipe as mp
import numpy as np
import time
import threading
import queue
import pyttsx3
import face_recognition
import pandas as pd
import database

# Setup Attendance CSV if not exists
if not os.path.exists(ATTENDANCE_FILE):
    df = pd.DataFrame(columns=[
        "Employee_ID", "Employee_Name", "Date", "Time", "Timestamp", 
        "Status", "Confidence", "Blink_Count", "Finger_Count", "Captured_Image"
    ])
    df.to_csv(ATTENDANCE_FILE, index=False)

def log_event(name, result, reason=""):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    msg = f"{timestamp} | {name} | {result}"
    if reason:
        msg += f" | {reason}"
    print(msg)
    with open(LOG_FILE, "a") as f:
        f.write(msg + "\n")

# ----------------- 2. VOICE FEEDBACK MODULE -----------------
# Speech Settings (Dynamic Globals)
VOICE_GENDER = "female"  # "male" or "female"
VOICE_VOLUME = 1.0       # 0.0 to 1.0
VOICE_SPEED = 160        # Words per minute (rate)

# Visual Notification Popup Parameters
popup_text = ""
popup_type = "info"      # "success", "error", "warning", "info"
popup_expiry = 0.0

def trigger_popup(text, p_type="info", duration=3.0):
    global popup_text, popup_type, popup_expiry
    popup_text = text
    popup_type = p_type
    popup_expiry = time.time() + duration

def draw_success_badge(img, center, radius=5):
    # Green circle
    cv2.circle(img, center, radius, (0, 180, 0), -1, cv2.LINE_AA)
    # White checkmark
    cx, cy = center
    p1 = (cx - 3, cy)
    p2 = (cx - 1, cy + 2)
    p3 = (cx + 3, cy - 2)
    cv2.line(img, p1, p2, (255, 255, 255), 1, cv2.LINE_AA)
    cv2.line(img, p2, p3, (255, 255, 255), 1, cv2.LINE_AA)

def draw_error_badge(img, center, radius=5):
    # Red circle
    cv2.circle(img, center, radius, (0, 0, 200), -1, cv2.LINE_AA)
    # White cross
    cx, cy = center
    p1 = (cx - 2, cy - 2)
    p2 = (cx + 2, cy + 2)
    p3 = (cx + 2, cy - 2)
    p4 = (cx - 2, cy + 2)
    cv2.line(img, p1, p2, (255, 255, 255), 1, cv2.LINE_AA)
    cv2.line(img, p3, p4, (255, 255, 255), 1, cv2.LINE_AA)

def draw_blocking_banner(img, reason):
    h, w, _ = img.shape
    banner_h = 40
    # draw a translucent dark red banner at the bottom
    overlay = img.copy()
    cv2.rectangle(overlay, (10, h - banner_h - 10), (w - 10, h - 10), (0, 0, 50), -1)
    cv2.rectangle(overlay, (10, h - banner_h - 10), (w - 10, h - 10), (0, 0, 150), 1)
    cv2.addWeighted(overlay, 0.7, img, 0.3, 0, img)
    # write the message in white/light red
    cv2.putText(img, reason, (20, h - 22), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (200, 200, 255), 1, cv2.LINE_AA)

def draw_success_screen(img, employee_name):
    h, w, _ = img.shape
    # Translucent green overlay
    overlay = img.copy()
    cv2.rectangle(overlay, (0, 0), (w, h), (0, 80, 0), -1)
    cv2.addWeighted(overlay, 0.4, img, 0.6, 0, img)
    
    # Draw a big checkmark circle at center
    cx, cy = int(w / 2), int(h / 2) - 40
    cv2.circle(img, (cx, cy), 35, (0, 220, 0), -1, cv2.LINE_AA)
    # White checkmark lines
    p1 = (cx - 15, cy)
    p2 = (cx - 4, cy + 11)
    p3 = (cx + 16, cy - 11)
    cv2.line(img, p1, p2, (255, 255, 255), 4, cv2.LINE_AA)
    cv2.line(img, p2, p3, (255, 255, 255), 4, cv2.LINE_AA)
    
    # Text lines
    text1 = "Attendance Taken Successfully"
    text2 = f"Welcome {employee_name}"
    
    (t1_w, t1_h), _ = cv2.getTextSize(text1, cv2.FONT_HERSHEY_SIMPLEX, 0.8, 2)
    (t2_w, t2_h), _ = cv2.getTextSize(text2, cv2.FONT_HERSHEY_SIMPLEX, 1.0, 2)
    
    cv2.putText(img, text1, (cx - int(t1_w / 2), cy + 70), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2, cv2.LINE_AA)
    cv2.putText(img, text2, (cx - int(t2_w / 2), cy + 115), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (100, 255, 100), 2, cv2.LINE_AA)

def log_voice_event(text):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    msg = f"{timestamp} | VOICE | Spoken: {text}"
    with open(LOG_FILE, "a") as f:
        f.write(msg + "\n")

speech_queue = queue.Queue()

def tts_worker():
    import pythoncom
    pythoncom.CoInitialize()
    engine = None
    try:
        print("Initializing Voice Feedback Engine...", flush=True)
        engine = pyttsx3.init()
        print("Voice Feedback Engine successfully initialized.", flush=True)
    except Exception as e:
        print(f"Voice Feedback Engine Initialization Error: {e}", flush=True)

    while True:
        text = speech_queue.get()
        if text is None:
            break
        if engine is not None:
            try:
                # Apply parameters dynamically
                engine.setProperty('volume', VOICE_VOLUME)
                engine.setProperty('rate', VOICE_SPEED)
                
                voices = engine.getProperty('voices')
                if len(voices) > 0:
                    if VOICE_GENDER.lower() == "male":
                        male_voice = next((v for v in voices if "david" in v.name.lower() or "male" in v.name.lower()), voices[0])
                        engine.setProperty('voice', male_voice.id)
                    else:
                        female_voice = next((v for v in voices if "zira" in v.name.lower() or "female" in v.name.lower()), voices[-1])
                        engine.setProperty('voice', female_voice.id)
                
                engine.say(text)
                engine.runAndWait()
            except Exception as e:
                print(f"Voice Feedback Error: {e}", flush=True)
        else:
            print(f"Voice Feedback [Disabled]: {text}", flush=True)
        speech_queue.task_done()
    
    pythoncom.CoUninitialize()

tts_thread = threading.Thread(target=tts_worker, daemon=True)
tts_thread.start()

def speak(text):
    speech_queue.put(text)

last_voice_feedback = ""
last_spoken_times = {}

def announce(text, p_type="info", display_text=None, force=False):
    global last_voice_feedback, last_spoken_times
    now = time.time()
    
    cooldown = 8.0
    if not force and text in last_spoken_times:
        if now - last_spoken_times[text] < cooldown:
            p_text = display_text if display_text is not None else text
            duration = max(3.0, len(p_text) / 15.0)
            trigger_popup(p_text, p_type, duration)
            return

    last_spoken_times[text] = now
    speak(text)
    log_voice_event(text)
    last_voice_feedback = text
    
    p_text = display_text if display_text is not None else text
    duration = max(3.0, len(p_text) / 15.0)
    trigger_popup(p_text, p_type, duration)

# ----------------- 3. FACE RECOGNITION MODULE ---------------
known_face_encodings = []
known_face_names = []
known_face_ids = []

def load_dataset():
    print("Loading employee dataset... (This might take a minute if you have many images)", flush=True)
    emp_id_counter = 101
    count = 0
    if not os.path.exists(DATASET_DIR):
        return

    for item in os.listdir(DATASET_DIR):
        item_path = os.path.join(DATASET_DIR, item)
        
        # 1. Handle directory (e.g., Emp_img/Employee1/img.jpg)
        if os.path.isdir(item_path):
            emp_name = item
            for img_name in os.listdir(item_path):
                if not img_name.lower().endswith(('.png', '.jpg', '.jpeg')):
                    continue
                img_path = os.path.join(item_path, img_name)
                print(f"Loading face: {emp_name} ({img_name})...", flush=True)
                try:
                    img = face_recognition.load_image_file(img_path)
                    encodings = face_recognition.face_encodings(img)
                    if encodings:
                        known_face_encodings.append(encodings[0])
                        known_face_names.append(emp_name)
                        known_face_ids.append(str(emp_id_counter))
                        count += 1
                    else:
                        print(f"Warning: No face found in {img_path}", flush=True)
                except Exception as e:
                    print(f"Error loading {img_path}: {e}", flush=True)
            emp_id_counter += 1
            
        # 2. Handle flat image files (e.g., Emp_img/Employee1.jpg)
        elif os.path.isfile(item_path) and item.lower().endswith(('.png', '.jpg', '.jpeg')):
            emp_name = os.path.splitext(item)[0]
            print(f"Loading face: {emp_name}...", flush=True)
            try:
                img = face_recognition.load_image_file(item_path)
                encodings = face_recognition.face_encodings(img)
                if encodings:
                    known_face_encodings.append(encodings[0])
                    known_face_names.append(emp_name)
                    known_face_ids.append(str(emp_id_counter))
                    count += 1
                else:
                    print(f"Warning: No face found in {item_path}", flush=True)
            except Exception as e:
                print(f"Error loading {item_path}: {e}", flush=True)
            emp_id_counter += 1

    print(f"Loaded {count} faces from dataset.", flush=True)

load_dataset()

# ----------------- 4. MEDIAPIPE MODULES --------------------
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(min_detection_confidence=0.7, min_tracking_confidence=0.7)
mp_draw = mp.solutions.drawing_utils
tip_ids = [4, 8, 12, 16, 20]

mp_face_mesh = mp.solutions.face_mesh
face_mesh = mp_face_mesh.FaceMesh(
    max_num_faces=1, refine_landmarks=True, 
    min_detection_confidence=0.5, min_tracking_confidence=0.5
)

def calculate_ear(eye_points, landmarks, img_w, img_h):
    pts = []
    for p in eye_points:
        lm = landmarks.landmark[p]
        pts.append((int(lm.x * img_w), int(lm.y * img_h)))
    
    def dist(p1, p2):
        return np.linalg.norm(np.array(p1) - np.array(p2))
        
    vertical_1 = dist(pts[1], pts[5])
    vertical_2 = dist(pts[2], pts[4])
    horizontal = dist(pts[0], pts[3])
    
    if horizontal == 0: return 0
    return (vertical_1 + vertical_2) / (2.0 * horizontal)

LEFT_EYE = [362, 385, 387, 263, 373, 380]
RIGHT_EYE = [33, 160, 158, 133, 153, 144]
EAR_THRESHOLD = 0.22
BLINK_CONSECUTIVE_FRAMES = 2

# ----------------- 5. CAMERA INITIALIZATION -----------------
def open_camera(max_index=3):
    for idx in range(max_index):
        print(f"Attempting to open webcam index {idx}...", flush=True)
        try:
            cap = cv2.VideoCapture(idx)
            if not cap.isOpened():
                print(f"Webcam index {idx} could not be opened.", flush=True)
                cap.release()
                continue
            
            print(f"Reading test frame from webcam index {idx}...", flush=True)
            ret, frame = cap.read()
            if ret and frame is not None and frame.size > 0:
                print(f"Webcam index {idx} successfully initialized. Shape: {frame.shape}", flush=True)
                return cap
            print(f"Webcam index {idx} opened but failed to read frame.", flush=True)
            cap.release()
        except Exception as e:
            print(f"Error opening webcam index {idx}: {e}", flush=True)
    return None

cap = open_camera()
if cap is None:
    print('Failed to open webcam. Please check your camera connection or settings.', flush=True)
    raise SystemExit(1)

# ----------------- 6. MAIN LOOP VARIABLES -----------------
current_person_name = "Unknown"
current_person_id = ""
face_match_confidence = 0.0

blink_counter = 0
total_blinks = 0
eye_closed = False
blink_detected_display_until = 0.0
finger_count = 0
prev_hand_detected = False
prev_finger_count_5 = False

# State transition logging variables
face_verified_logged = False
fingers_verified_logged = False
blink_verified_logged = False
blocked_reason_logged = ""

last_voice_feedback = ""
def smart_speak(text):
    global last_voice_feedback
    if text != last_voice_feedback:
        speak(text)
        last_voice_feedback = text

process_this_frame = True

# Cache attendance checks for today to avoid reading CSV every frame
marked_today_cache = set()
def load_marked_today():
    today = datetime.now().strftime("%Y-%m-%d")
    df = pd.read_csv(ATTENDANCE_FILE)
    marked = df[df['Date'] == today]['Employee_ID'].tolist()
    for m in marked:
        marked_today_cache.add(str(m))

load_marked_today()

def has_marked_today(emp_id):
    return str(emp_id) in marked_today_cache

def mark_attendance(emp_id):
    marked_today_cache.add(str(emp_id))

last_office_check_time = 0
cached_office_open = True
cached_office_msg = ""

def check_office_hours():
    global last_office_check_time, cached_office_open, cached_office_msg
    now_ts = time.time()
    if now_ts - last_office_check_time > 60:
        try:
            settings = database.execute_query("SELECT Entry_Time, Exit_Time FROM settings WHERE ID = 1", fetch_one=True)
            if settings:
                now = datetime.now()
                is_open = True
                msg = ""
                
                if settings.get("Entry_Time"):
                    entry_time_str = str(settings["Entry_Time"])
                    parts = entry_time_str.split(':')
                    if len(parts) >= 2:
                        entry_dt = now.replace(hour=int(parts[0]), minute=int(parts[1]), second=int(parts[2]) if len(parts)>2 else 0, microsecond=0)
                        if now < entry_dt:
                            is_open = False
                            msg = "Office is closed"
                
                if is_open and settings.get("Exit_Time"):
                    exit_time_str = str(settings["Exit_Time"])
                    parts = exit_time_str.split(':')
                    if len(parts) >= 2:
                        exit_dt = now.replace(hour=int(parts[0]), minute=int(parts[1]), second=int(parts[2]) if len(parts)>2 else 0, microsecond=0)
                        if now >= exit_dt:
                            is_open = False
                            msg = "Office is closed"
                            
                cached_office_open = is_open
                cached_office_msg = msg
        except Exception as e:
            pass
        last_office_check_time = now_ts
        
    return cached_office_open, cached_office_msg


def save_attendance(emp_id, emp_name, confidence, blink_count, finger_count, frame_to_save):
    print("[INFO] Attendance Function Called", flush=True)
    try:
        emp_folder = os.path.join(CAPTURE_DIR, emp_name)
        if not os.path.exists(emp_folder):
            os.makedirs(emp_folder)
        
        now = datetime.now()
        date_str = now.strftime("%Y-%m-%d")
        time_str = now.strftime("%H:%M:%S")
        timestamp_str = now.strftime("%Y%m%d_%H%M%S")
        timestamp_db = now.strftime("%Y-%m-%d %H:%M:%S")
        
        filename = f"{emp_name}_{timestamp_str}.jpg"
        filepath = os.path.join(emp_folder, filename)
        
        save_frame = frame_to_save.copy()
        cv2.putText(save_frame, "CAPTURING IMAGE...", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 255, 255), 3)
        cv2.imwrite(filepath, save_frame)
        
        new_record = pd.DataFrame([{
            "Employee_ID": emp_id,
            "Employee_Name": emp_name,
            "Date": date_str,
            "Time": time_str,
            "Timestamp": timestamp_db,
            "Status": "Present",
            "Confidence": confidence,
            "Blink_Count": blink_count,
            "Finger_Count": finger_count,
            "Captured_Image": filepath.replace('\\', '/')
        }])
        new_record.to_csv(ATTENDANCE_FILE, mode='a', header=False, index=False)
        
        mark_attendance(emp_id)
        print("[INFO] Attendance Saved Successfully", flush=True)
        log_event(emp_name, "SUCCESS", "Attendance Marked")
        
        # Voice success trigger
        announce(f"Attendance taken successfully. Welcome {emp_name}", "success", f"Attendance Taken Successfully\nWelcome {emp_name}", force=True)
        return True
    except Exception as e:
        error_msg = f"Failed to save attendance: {str(e)}"
        print(f"[ERROR] {error_msg}", flush=True)
        log_event(emp_name, "FAILED", error_msg)
        trigger_popup(error_msg, "error", 4.0)
        return False

# ----------------- 7. MAIN EVENT LOOP ---------------------
window_name = 'Smart Attendance System'
cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)
print("System Ready! Press 'q' to quit.")

face_loc_cache = []
last_person_seen_time = time.time()
window_visible = True

while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)
    img_h, img_w, _ = frame.shape
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    
    # 1. FACE RECOGNITION (Alternate frames)
    if process_this_frame:
        small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
        rgb_small_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)
        
        face_locations = face_recognition.face_locations(rgb_small_frame)
        face_encodings = face_recognition.face_encodings(rgb_small_frame, face_locations)
        
        face_loc_cache = face_locations
        
        if len(face_locations) > 1:
            current_person_name = "Multiple"
            current_person_id = ""
            face_match_confidence = 0.0
            total_blinks = 0
            announce("Multiple faces detected. Please stand alone.", "error", "Multiple Faces Detected\nPlease stand alone.")
        elif len(face_encodings) > 0:
            face_encoding = face_encodings[0]
            face_loc = face_locations[0]
            
            if len(known_face_encodings) > 0:
                matches = face_recognition.compare_faces(known_face_encodings, face_encoding, tolerance=0.5)
                face_distances = face_recognition.face_distance(known_face_encodings, face_encoding)
                
                if len(face_distances) > 0:
                    best_match_index = np.argmin(face_distances)
                    if matches[best_match_index]:
                        if current_person_name != known_face_names[best_match_index]:
                            # Reset states when new person appears
                            current_person_name = known_face_names[best_match_index]
                            current_person_id = known_face_ids[best_match_index]
                            total_blinks = 0
                            last_voice_feedback = ""
                            face_verified_logged = False
                            fingers_verified_logged = False
                            blink_verified_logged = False
                            blocked_reason_logged = ""
                            
                            if has_marked_today(current_person_id):
                                announce("Attendance has already been recorded today.", "warning", "Attendance Already Recorded Today")
                            else:
                                announce("Verifying identity. Please wait.", "info", "Verifying Identity...")
                            
                        dist = face_distances[best_match_index]
                        face_match_confidence = round((1.0 - dist) * 100, 2)
                    else:
                        if current_person_name != "Unknown":
                            current_person_name = "Unknown"
                            current_person_id = ""
                            face_match_confidence = 0.0
                            total_blinks = 0
                            last_voice_feedback = ""
                            face_verified_logged = False
                            fingers_verified_logged = False
                            blink_verified_logged = False
                            blocked_reason_logged = ""
                            announce("Face not recognized. Attendance rejected.", "error", "Unknown Person\nFace not recognized.")
                            log_event("Unknown", "FAILED", "Face Not Recognized")
            else:
                if current_person_name != "Unknown":
                    current_person_name = "Unknown"
                    current_person_id = ""
                    face_match_confidence = 0.0
                    total_blinks = 0
                    last_voice_feedback = ""
                    face_verified_logged = False
                    fingers_verified_logged = False
                    blink_verified_logged = False
                    blocked_reason_logged = ""
                    announce("Face not recognized. Attendance rejected.", "error", "Unknown Person\nFace not recognized.")
        else:
            # No face detected
            if current_person_name != "":
                current_person_name = ""
                current_person_id = ""
                face_match_confidence = 0.0
                total_blinks = 0
                last_voice_feedback = ""
                face_verified_logged = False
                fingers_verified_logged = False
                blink_verified_logged = False
                blocked_reason_logged = ""

    if len(face_loc_cache) > 0:
        last_person_seen_time = time.time()

    process_this_frame = not process_this_frame

    # Draw face box
    for face_loc in face_loc_cache:
        top, right, bottom, left = face_loc
        top *= 4; right *= 4; bottom *= 4; left *= 4
        color = (0, 255, 0) if current_person_name not in ["Unknown", ""] else (0, 0, 255)
        cv2.rectangle(frame, (left, top), (right, bottom), color, 2)

    # 2. LIVENESS DETECTION (EYE BLINK) - RUN CONTINUOUSLY
    fm_results = face_mesh.process(rgb_frame)
    ear = None
    current_eye_status = "Eyes Open"
    
    if fm_results.multi_face_landmarks:
        face_landmarks = fm_results.multi_face_landmarks[0]
        left_ear = calculate_ear(LEFT_EYE, face_landmarks, img_w, img_h)
        right_ear = calculate_ear(RIGHT_EYE, face_landmarks, img_w, img_h)
        ear = (left_ear + right_ear) / 2.0
        
        if ear < EAR_THRESHOLD:
            blink_counter += 1
            eye_closed = True
            current_eye_status = "Eyes Closed"
        else:
            if eye_closed:
                if blink_counter >= BLINK_CONSECUTIVE_FRAMES:
                    total_blinks += 1
                    blink_detected_display_until = time.time() + 0.8
                    print(f"[INFO] Eye Blink Count = {total_blinks}", flush=True)
                    if current_person_name not in ["Unknown", "", "Multiple"] and not has_marked_today(current_person_id):
                        if total_blinks == 1:
                            announce("Verifying identity. Please wait.", "info", "Verifying Identity...\nBlinks: 1/2", force=True)
                eye_closed = False
                blink_counter = 0
            current_eye_status = "Eyes Open"
    else:
        eye_closed = False
        blink_counter = 0
        current_eye_status = "Eyes Open"
        
    if time.time() < blink_detected_display_until:
        current_eye_status = "Blink Detected"

    # 3. GESTURE VERIFICATION (Runs continuously)
    hand_results = hands.process(rgb_frame)
    finger_count = 0
    hand_detected = "No"
    
    if hand_results.multi_hand_landmarks:
        hand_detected = "Yes"
        if not prev_hand_detected:
            print("[INFO] Hand Detected", flush=True)
            prev_hand_detected = True
            
        for hand_idx, hand_landmarks in enumerate(hand_results.multi_hand_landmarks):
            mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
            
            # Get handedness label (Left or Right)
            handedness = hand_results.multi_handedness[hand_idx].classification[0].label
            lm = hand_landmarks.landmark
            
            fingers = []
            
            # 1. Thumb Check (Dual: Handedness relative X coordinate + Distance fallback)
            if handedness == "Left":
                thumb_open_handedness = lm[tip_ids[0]].x > lm[tip_ids[0] - 1].x
            else:  # Right hand
                thumb_open_handedness = lm[tip_ids[0]].x < lm[tip_ids[0] - 1].x
                
            # Distance fallback: open thumb is extended further from pinky base (17) than the thumb base (2) is
            def get_dist(p1, p2):
                return np.sqrt((lm[p1].x - lm[p2].x)**2 + (lm[p1].y - lm[p2].y)**2)
            
            dist_tip_to_pinky = get_dist(4, 17)
            dist_base_to_pinky = get_dist(2, 17)
            thumb_open_distance = (dist_tip_to_pinky > dist_base_to_pinky * 1.02)
            
            if thumb_open_handedness or thumb_open_distance:
                fingers.append(1)
            else:
                fingers.append(0)
                
            # 2. Other 4 fingers (extended upwards)
            for id in range(1, 5):
                if lm[tip_ids[id]].y < lm[tip_ids[id] - 2].y:
                    fingers.append(1)
                else:
                    fingers.append(0)
                    
            finger_count = fingers.count(1)
            
        if finger_count == 5 and not prev_finger_count_5:
            print("[INFO] Finger Count = 5", flush=True)
            prev_finger_count_5 = True
        elif finger_count != 5:
            prev_finger_count_5 = False
            
        # Voice notification while verifying (only if we've blinked twice but finger count is not 5)
        if current_person_name not in ["Unknown", "", "Multiple"] and not has_marked_today(current_person_id) and total_blinks >= 2:
            if finger_count != 5:
                announce("Please show all five fingers.", "warning", f"Five Finger Gesture Not Detected\nFingers detected: {finger_count}")
    else:
        prev_hand_detected = False
        prev_finger_count_5 = False
        
        # If hand is not detected but blink verification is completed
        if current_person_name not in ["Unknown", "", "Multiple"] and not has_marked_today(current_person_id) and total_blinks >= 2:
            announce("Please show all five fingers.", "warning", "Five Finger Gesture Not Detected\nPlease show 5 fingers.")

    # 4. ATTENDANCE LOGIC
    face_matched = (current_person_name not in ["Unknown", "", "Multiple"])
    blink_verified = (total_blinks >= 2)
    fingers_verified = (finger_count == 5)

    # State transition console logs (only log once when transitioning to True)
    if face_matched:
        if not face_verified_logged:
            print("[INFO] Face Verified", flush=True)
            face_verified_logged = True
    else:
        face_verified_logged = False

    if fingers_verified:
        if not fingers_verified_logged:
            print("[INFO] Five Fingers Verified", flush=True)
            fingers_verified_logged = True
    else:
        fingers_verified_logged = False

    if blink_verified:
        if not blink_verified_logged:
            print("[INFO] Eye Blink Verified", flush=True)
            blink_verified_logged = True
    else:
        blink_verified_logged = False

    # Blocked reason / failed condition detection
    failed_msg = ""
    showing_blocking_banner = False
    office_open, office_msg = check_office_hours()
    
    if current_person_name != "":
        if not office_open:
            failed_msg = f"Attendance blocked: {office_msg}."
            showing_blocking_banner = True
        elif current_person_name == "Multiple":
            failed_msg = "Attendance not recorded because Multiple Faces Detected."
            showing_blocking_banner = True
        elif current_person_name == "Unknown":
            failed_msg = "Attendance not recorded because Face Verification failed."
            showing_blocking_banner = True
        elif has_marked_today(current_person_id):
            failed_msg = "Attendance already recorded today."
            showing_blocking_banner = True
        elif not (face_matched and blink_verified and fingers_verified):
            reasons = []
            if not face_matched:
                reasons.append("Face Verification")
            if not blink_verified:
                reasons.append("Eye Blink Verification")
            if not fingers_verified:
                reasons.append("Five Finger Verification")
            
            if len(reasons) == 3:
                reason_str = "Face Verification, Eye Blink Verification, and Five Finger Verification"
            elif len(reasons) == 2:
                reason_str = f"{reasons[0]} and {reasons[1]}"
            else:
                reason_str = reasons[0]
                
            failed_msg = f"Attendance not recorded because {reason_str} failed."
            showing_blocking_banner = True

    if showing_blocking_banner:
        if failed_msg != blocked_reason_logged:
            print(failed_msg, flush=True)
            blocked_reason_logged = failed_msg
    else:
        blocked_reason_logged = ""

    # Call attendance saving function immediately when conditions are satisfied
    if face_matched and blink_verified and fingers_verified and not has_marked_today(current_person_id) and office_open:
        # Freeze the camera feed for the capture alert
        announce("Please look at the camera.", "info", "Capturing Image...\nLook at the camera.", force=True)
        
        success = save_attendance(current_person_id, current_person_name, face_match_confidence, total_blinks, finger_count, frame)
        if success:
            frame_marked = frame.copy()
            draw_success_screen(frame_marked, current_person_name)
            cv2.imshow(window_name, frame_marked)
            cv2.waitKey(2000)
            
            # Reset verification states
            total_blinks = 0
            finger_count = 0
            blink_counter = 0
            eye_closed = False
            face_verified_logged = False
            fingers_verified_logged = False
            blink_verified_logged = False
            blocked_reason_logged = ""

    # 5. DASHBOARD OVERLAY
    overlay = frame.copy()
    cv2.rectangle(overlay, (8, 8), (228, 150), (0, 0, 0), -1)
    alpha = 0.6
    cv2.addWeighted(overlay, alpha, frame, 1 - alpha, 0, frame)

    disp_name = current_person_name if current_person_name else "Scanning..."
    cv2.putText(frame, f"Name: {disp_name}", (15, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.35, (255, 255, 255), 1, cv2.LINE_AA)
    
    now = datetime.now()
    cv2.putText(frame, f"Date: {now.strftime('%Y-%m-%d')}  Time: {now.strftime('%H:%M:%S')}", (15, 33), cv2.FONT_HERSHEY_SIMPLEX, 0.3, (200, 200, 200), 1, cv2.LINE_AA)
    
    cv2.line(frame, (15, 40), (220, 40), (80, 80, 80), 1, cv2.LINE_AA)
    
    eye_status_color = (0, 255, 255) if current_eye_status == "Blink Detected" else (0, 0, 255) if current_eye_status == "Eyes Closed" else (0, 255, 0)
    cv2.putText(frame, f"Eye Status: {current_eye_status}", (15, 52), cv2.FONT_HERSHEY_SIMPLEX, 0.35, eye_status_color, 1, cv2.LINE_AA)
    cv2.putText(frame, f"Eye Blink Count: {total_blinks}", (15, 64), cv2.FONT_HERSHEY_SIMPLEX, 0.35, (255, 255, 255), 1, cv2.LINE_AA)
    
    blink_ver_str = "Yes" if blink_verified else "No"
    blink_ver_color = (0, 255, 0) if blink_verified else (0, 0, 255)
    cv2.putText(frame, "Blink Verified: ", (15, 76), cv2.FONT_HERSHEY_SIMPLEX, 0.35, (255, 255, 255), 1, cv2.LINE_AA)
    cv2.putText(frame, blink_ver_str, (100, 76), cv2.FONT_HERSHEY_SIMPLEX, 0.35, blink_ver_color, 1, cv2.LINE_AA)
    
    cv2.line(frame, (15, 82), (220, 82), (80, 80, 80), 1, cv2.LINE_AA)
    
    cv2.putText(frame, "Face Match:", (15, 95), cv2.FONT_HERSHEY_SIMPLEX, 0.35, (255, 255, 255), 1, cv2.LINE_AA)
    cv2.putText(frame, "Five Fingers:", (15, 108), cv2.FONT_HERSHEY_SIMPLEX, 0.35, (255, 255, 255), 1, cv2.LINE_AA)
    cv2.putText(frame, "Eye Blink:", (15, 121), cv2.FONT_HERSHEY_SIMPLEX, 0.35, (255, 255, 255), 1, cv2.LINE_AA)
    
    if face_matched:
        draw_success_badge(frame, (125, 92))
    else:
        draw_error_badge(frame, (125, 92))
        
    if fingers_verified:
        draw_success_badge(frame, (125, 105))
    else:
        draw_error_badge(frame, (125, 105))
        
    if blink_verified:
        draw_success_badge(frame, (125, 118))
    else:
        draw_error_badge(frame, (125, 118))
        
    cv2.line(frame, (15, 127), (220, 127), (80, 80, 80), 1, cv2.LINE_AA)
    
    if current_person_name not in ["Unknown", "", "Multiple"] and has_marked_today(current_person_id):
        trigger_status = "Already Marked"
        trigger_color = (0, 165, 255)
    elif not office_open:
        trigger_status = "Office Closed"
        trigger_color = (0, 0, 255)
    else:
        trigger_status = "Activated" if (face_matched and blink_verified and fingers_verified) else "Waiting"
        trigger_color = (0, 215, 255) if trigger_status == "Activated" else (255, 255, 0)
    cv2.putText(frame, "Attendance Trigger: ", (15, 142), cv2.FONT_HERSHEY_SIMPLEX, 0.32, (255, 255, 255), 1, cv2.LINE_AA)
    cv2.putText(frame, trigger_status, (132, 142), cv2.FONT_HERSHEY_SIMPLEX, 0.35, trigger_color, 1, cv2.LINE_AA)

    # 6. BLOCKING REASON BANNER
    if showing_blocking_banner and failed_msg:
        draw_blocking_banner(frame, failed_msg)

    if current_person_name == "Unknown":
        cv2.putText(frame, "UNKNOWN PERSON", (int(img_w/2 - 150), 100), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 3, cv2.LINE_AA)
    elif current_person_name == "Multiple":
        cv2.putText(frame, "MULTIPLE FACES DETECTED", (int(img_w/2 - 200), 100), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 3, cv2.LINE_AA)



    # 7. VISUAL NOTIFICATION POPUP (Bottom Center)
    if time.time() < popup_expiry and popup_text:
        box_w = 480
        lines = popup_text.split('\n')
        box_h = 45 + len(lines) * 20
        box_x = int((img_w - box_w) / 2)
        box_y = int(img_h - box_h - 20)
        if showing_blocking_banner:
            box_y -= 50
        
        if popup_type == "success":
            bg_color = (0, 100, 0)       # Dark Green
            border_color = (50, 205, 50)  # Lime Green
            text_color = (255, 255, 255)
        elif popup_type == "error":
            bg_color = (0, 0, 100)       # Dark Red
            border_color = (0, 0, 255)    # Red
            text_color = (255, 255, 255)
        elif popup_type == "warning":
            bg_color = (0, 69, 255)      # Orange-Red
            border_color = (0, 165, 255)  # Orange
            text_color = (255, 255, 255)
        else:
            bg_color = (139, 0, 0)       # Dark Blue
            border_color = (255, 0, 0)    # Blue
            text_color = (255, 255, 255)
            
        popup_overlay = frame.copy()
        cv2.rectangle(popup_overlay, (box_x, box_y), (box_x + box_w, box_y + box_h), bg_color, -1)
        cv2.rectangle(popup_overlay, (box_x, box_y), (box_x + box_w, box_y + box_h), border_color, 2)
        
        cv2.addWeighted(popup_overlay, 0.85, frame, 0.15, 0, frame)
        
        prefix_text = "[SUCCESS] " if popup_type == "success" else "[REJECTED] " if popup_type == "error" else "[WARNING] " if popup_type == "warning" else "[INFO] "
        
        y_offset = box_y + 25
        for i, line in enumerate(lines):
            line_text = prefix_text + line if i == 0 else "          " + line
            cv2.putText(frame, line_text, (box_x + 15, y_offset + i * 20), cv2.FONT_HERSHEY_SIMPLEX, 0.5, text_color, 2)

    time_since_last_person = time.time() - last_person_seen_time
    
    if time_since_last_person > 5.0:
        if window_visible:
            print("No person detected for 5 seconds. Hiding camera window...", flush=True)
            cv2.destroyWindow(window_name)
            window_visible = False
    else:
        if not window_visible:
            print("Person detected! Showing camera window...", flush=True)
            cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)
            window_visible = True
            
    # Keypress polling and hotkey handling
    if window_visible:
        cv2.imshow(window_name, frame)
        key = cv2.waitKey(1) & 0xFF
    else:
        key = cv2.waitKey(1) & 0xFF
        time.sleep(0.03)
        
    if key != 255:  # If a key was actually pressed
        if key == ord('q'):
            break
        elif key == ord('g') or key == ord('G'):
            VOICE_GENDER = "male" if VOICE_GENDER == "female" else "female"
            print(f"Voice gender toggled to: {VOICE_GENDER}", flush=True)
            trigger_popup(f"Voice Gender: {VOICE_GENDER.upper()}", "info", 1.5)
        elif key in [ord('+'), ord('=')]:
            VOICE_VOLUME = min(1.0, VOICE_VOLUME + 0.1)
            print(f"Voice volume set to: {int(VOICE_VOLUME * 100)}%", flush=True)
            trigger_popup(f"Volume: {int(VOICE_VOLUME * 100)}%", "info", 1.5)
        elif key in [ord('-'), ord('_')]:
            VOICE_VOLUME = max(0.0, VOICE_VOLUME - 0.1)
            print(f"Voice volume set to: {int(VOICE_VOLUME * 100)}%", flush=True)
            trigger_popup(f"Volume: {int(VOICE_VOLUME * 100)}%", "info", 1.5)
        elif key in [ord(']'), ord('}')]:
            VOICE_SPEED = min(300, VOICE_SPEED + 10)
            print(f"Voice speed set to: {VOICE_SPEED} WPM", flush=True)
            trigger_popup(f"Speech Speed: {VOICE_SPEED} WPM", "info", 1.5)
        elif key in [ord('['), ord('{')]:
            VOICE_SPEED = max(100, VOICE_SPEED - 10)
            print(f"Voice speed set to: {VOICE_SPEED} WPM", flush=True)
            trigger_popup(f"Speech Speed: {VOICE_SPEED} WPM", "info", 1.5)

cap.release()
cv2.destroyAllWindows()
speech_queue.put(None)
tts_thread.join(timeout=2.0)