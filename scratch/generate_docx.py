
"""
Generates the Smart Attendance System project documentation as a .docx Word file.
"""

import os
from docx import Document
from docx.shared import Pt, RGBColor, Inches, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import copy

# ─── Output path ───────────────────────────────────────────────────────────────
OUTPUT_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "Smart_Attendance_System_Documentation.docx"
)

# ─── Colour palette ────────────────────────────────────────────────────────────
NAVY       = RGBColor(0x1A, 0x1A, 0x2E)   # page/heading dark
ACCENT     = RGBColor(0x00, 0x78, 0xD4)   # Microsoft-blue accent
WHITE      = RGBColor(0xFF, 0xFF, 0xFF)
LIGHT_GRAY = RGBColor(0xF2, 0xF2, 0xF2)
MID_GRAY   = RGBColor(0xCC, 0xCC, 0xCC)
DARK_GRAY  = RGBColor(0x40, 0x40, 0x40)
GREEN      = RGBColor(0x10, 0x78, 0x3A)
HEADER_BG  = RGBColor(0x00, 0x78, 0xD4)   # table header blue

# ─── Helpers ───────────────────────────────────────────────────────────────────

def set_cell_bg(cell, rgb: RGBColor):
    """Fill a table cell with a solid background colour."""
    tc   = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd  = OxmlElement('w:shd')
    hex_color = '{:02X}{:02X}{:02X}'.format(rgb[0], rgb[1], rgb[2])
    shd.set(qn('w:val'),   'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'),  hex_color)
    tcPr.append(shd)

def set_cell_border(cell, color="CCCCCC", width="4"):
    """Add thin borders around a cell."""
    tc   = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcBorders = OxmlElement('w:tcBorders')
    for side in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        border = OxmlElement(f'w:{side}')
        border.set(qn('w:val'),   'single')
        border.set(qn('w:sz'),    width)
        border.set(qn('w:space'), '0')
        border.set(qn('w:color'), color)
        tcBorders.append(border)
    tcPr.append(tcBorders)

def add_page_break(doc):
    doc.add_page_break()

def para_space(para, before=0, after=6):
    para.paragraph_format.space_before = Pt(before)
    para.paragraph_format.space_after  = Pt(after)

# ─── Document bootstrap ────────────────────────────────────────────────────────

doc = Document()

# Page margins
for section in doc.sections:
    section.top_margin    = Cm(2.0)
    section.bottom_margin = Cm(2.0)
    section.left_margin   = Cm(2.5)
    section.right_margin  = Cm(2.5)

# ─── Heading styles ────────────────────────────────────────────────────────────

def style_heading1(para, text):
    para.clear()
    run = para.add_run(text)
    run.font.size  = Pt(20)
    run.font.bold  = True
    run.font.color.rgb = WHITE
    para.paragraph_format.space_before = Pt(0)
    para.paragraph_format.space_after  = Pt(6)
    # Blue shading behind heading
    pPr  = para._p.get_or_add_pPr()
    shd  = OxmlElement('w:shd')
    shd.set(qn('w:val'),   'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'),  '0078D4')
    pPr.append(shd)
    para.paragraph_format.left_indent  = Pt(6)

def add_h1(doc, text):
    para = doc.add_paragraph()
    style_heading1(para, text)
    return para

def add_h2(doc, text):
    para = doc.add_paragraph()
    para.clear()
    run = para.add_run(text)
    run.font.size  = Pt(14)
    run.font.bold  = True
    run.font.color.rgb = ACCENT
    para.paragraph_format.space_before = Pt(14)
    para.paragraph_format.space_after  = Pt(4)
    return para

def add_h3(doc, text):
    para = doc.add_paragraph()
    para.clear()
    run = para.add_run(text)
    run.font.size  = Pt(12)
    run.font.bold  = True
    run.font.color.rgb = DARK_GRAY
    para.paragraph_format.space_before = Pt(10)
    para.paragraph_format.space_after  = Pt(3)
    return para

def add_body(doc, text, bold=False, italic=False, color=None):
    para = doc.add_paragraph()
    run  = para.add_run(text)
    run.font.size = Pt(10.5)
    run.font.bold   = bold
    run.font.italic = italic
    if color:
        run.font.color.rgb = color
    para_space(para, before=0, after=4)
    return para

def add_bullet(doc, text, level=0):
    para = doc.add_paragraph(style='List Bullet')
    run  = para.add_run(text)
    run.font.size = Pt(10.5)
    para.paragraph_format.left_indent = Pt(18 + level * 18)
    para_space(para, before=0, after=3)
    return para

def add_code_block(doc, text):
    """Monospace shaded block for code/schema snippets."""
    para = doc.add_paragraph()
    run  = para.add_run(text)
    run.font.name = 'Courier New'
    run.font.size = Pt(8.5)
    run.font.color.rgb = RGBColor(0x20, 0x20, 0x20)
    para.paragraph_format.left_indent  = Pt(12)
    para.paragraph_format.right_indent = Pt(12)
    para_space(para, before=2, after=2)
    pPr = para._p.get_or_add_pPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'),   'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'),  'F0F0F0')
    pPr.append(shd)
    return para

# ─── Table builder ─────────────────────────────────────────────────────────────

def add_table(doc, headers, rows, col_widths=None):
    n_cols = len(headers)
    table  = doc.add_table(rows=1 + len(rows), cols=n_cols)
    table.style = 'Table Grid'
    table.alignment = WD_TABLE_ALIGNMENT.LEFT

    # Header row
    hdr = table.rows[0]
    for i, h in enumerate(headers):
        cell = hdr.cells[i]
        set_cell_bg(cell, HEADER_BG)
        set_cell_border(cell, color="0078D4", width="6")
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        run = p.add_run(h)
        run.font.bold       = True
        run.font.size       = Pt(9.5)
        run.font.color.rgb  = WHITE

    # Data rows
    for r_idx, row_data in enumerate(rows):
        row = table.rows[r_idx + 1]
        bg  = LIGHT_GRAY if r_idx % 2 == 0 else WHITE
        for c_idx, cell_text in enumerate(row_data):
            cell = row.cells[c_idx]
            set_cell_bg(cell, bg)
            set_cell_border(cell, color="CCCCCC", width="4")
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            p = cell.paragraphs[0]
            run = p.add_run(str(cell_text))
            run.font.size = Pt(9.5)

    # Column widths
    if col_widths:
        for row in table.rows:
            for i, w in enumerate(col_widths):
                row.cells[i].width = Inches(w)

    # Space after table
    doc.add_paragraph().paragraph_format.space_after = Pt(6)
    return table

# ══════════════════════════════════════════════════════════════════════════════
# ░░░  SECTION 1 — TITLE PAGE  ░░░
# ══════════════════════════════════════════════════════════════════════════════

# Full-page title block
title_para = doc.add_paragraph()
title_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
para_space(title_para, before=60, after=10)
run = title_para.add_run("SMART ATTENDANCE SYSTEM")
run.font.size      = Pt(32)
run.font.bold      = True
run.font.color.rgb = NAVY

sub_para = doc.add_paragraph()
sub_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
run2 = sub_para.add_run("AI-Powered Face Recognition Attendance Management\nwith Liveness Detection & Cloud Synchronization")
run2.font.size      = Pt(14)
run2.font.italic    = True
run2.font.color.rgb = ACCENT
para_space(sub_para, before=4, after=30)

# Divider line
div = doc.add_paragraph("─" * 72)
div.alignment = WD_ALIGN_PARAGRAPH.CENTER
para_space(div, before=0, after=20)

# Info table on title page
add_table(doc,
    ["Field", "Details"],
    [
        ["Project Name",  "Smart Attendance System"],
        ["Version",       "1.0.0"],
        ["Date",          "June 2026"],
        ["Developer",     "Manas Rana"],
        ["Repository",    "manasrana220-ux / Smart-Attendance-System"],
        ["Platform",      "Windows Desktop Application (Electron)"],
        ["Backend",       "Python 3.x + Flask REST API"],
        ["Frontend",      "React.js 19 (Vite 8)"],
        ["Database",      "SQLite (local) / MySQL (optional cloud)"],
        ["AI Engine",     "face_recognition + MediaPipe"],
        ["Installer",     "Smart Attend Setup 0.0.0.exe (~452 MB)"],
    ],
    col_widths=[2.0, 4.0]
)

add_page_break(doc)

# ══════════════════════════════════════════════════════════════════════════════
# ░░░  SECTION 2 — ABSTRACT  ░░░
# ══════════════════════════════════════════════════════════════════════════════

add_h1(doc, "2.  Abstract")
doc.add_paragraph()

add_body(doc, (
    "The Smart Attendance System is a fully integrated, AI-powered desktop application designed to "
    "automate and digitize the employee attendance recording process in organizations. It replaces "
    "traditional manual registers and card-swipe machines with a sophisticated facial recognition "
    "system that identifies employees in real-time using a standard webcam feed."
))
add_body(doc, (
    "The system incorporates multi-layer liveness detection — including eye blink verification "
    "(Eye Aspect Ratio via MediaPipe FaceMesh) and hand gesture recognition (five-finger count "
    "via MediaPipe Hands) — to prevent spoofing attacks such as using a photograph of an employee "
    "instead of the real person."
))
add_body(doc, (
    "The application ships as a standalone Windows desktop executable powered by Electron, bundling "
    "both the Python Flask backend and the React.js frontend into a single installable package (~452 MB). "
    "Data is stored locally in an SQLite database and optionally synchronized to a remote MySQL server "
    "via a cloud sync engine running in the background."
))
add_body(doc, (
    "Key capabilities include: automated absent marking with email notifications, leave and office-movement "
    "management, AI-driven attendance analytics, a notice board for organizational broadcasts, secure "
    "employee portal with OTP-based password reset, and a full cloud backup/restore system."
))

add_page_break(doc)

# ══════════════════════════════════════════════════════════════════════════════
# ░░░  SECTION 3 — TABLE OF CONTENTS  ░░░
# ══════════════════════════════════════════════════════════════════════════════

add_h1(doc, "3.  Table of Contents")
doc.add_paragraph()

toc_rows = [
    ["1",  "Title Page",                       "Project identification and metadata"],
    ["2",  "Abstract",                          "Short summary of the project"],
    ["3",  "Table of Contents",                 "This section"],
    ["4",  "Introduction",                      "Background, motivation, and problem statement"],
    ["5",  "Overview",                          "System architecture, data flow, and module map"],
    ["6",  "Scope / Deliverables",              "Features, tech stack, APIs, DB schema"],
    ["7",  "Project Output",                    "Results, application screens, and deliverables"],
    ["8",  "Issues",                            "Known bugs, challenges, and limitations"],
    ["9",  "Future Features / Improvements",    "Planned enhancements and roadmap"],
    ["10", "Conclusion",                        "Final summary"],
    ["11", "References",                        "Tools, libraries, and research papers"],
]
add_table(doc, ["#", "Section", "Description"], toc_rows, col_widths=[0.4, 2.2, 3.8])

add_page_break(doc)

# ══════════════════════════════════════════════════════════════════════════════
# ░░░  SECTION 4 — INTRODUCTION  ░░░
# ══════════════════════════════════════════════════════════════════════════════

add_h1(doc, "4.  Introduction")

add_h2(doc, "4.1  Background")
add_body(doc, (
    "Attendance management is a fundamental HR operation in every organization. Traditional methods — "
    "paper registers, punch cards, RFID swipe cards — have critical weaknesses:"
))
add_bullet(doc, "Buddy Punching: One employee marking attendance for another")
add_bullet(doc, "No real-time visibility: Data is only available after manual compilation")
add_bullet(doc, "High administrative overhead: Daily manual review of records")
add_bullet(doc, "No automated absentee notifications")
add_body(doc, (
    "Biometric systems exist but are expensive hardware solutions. A software-only solution using a "
    "standard webcam can provide the same level of security at a fraction of the cost."
))

add_h2(doc, "4.2  Motivation")
add_body(doc, "This project was built to address these challenges by creating a completely self-contained, AI-powered attendance system that:")
add_bullet(doc, "Uses a standard webcam — no special hardware needed")
add_bullet(doc, "Recognizes employees automatically using deep learning face embeddings (128-dimensional dlib model)")
add_bullet(doc, "Prevents fraud through liveness detection (blink + hand gesture)")
add_bullet(doc, "Provides both Admin and Employee dashboards with full management capability")
add_bullet(doc, "Sends automated email notifications for absent employees")
add_bullet(doc, "Works fully offline with optional cloud synchronization")

add_h2(doc, "4.3  Problem Statement")
add_body(doc, "Design and implement a face-recognition-based attendance system that:")
add_bullet(doc, "Correctly identifies registered employees from a webcam feed")
add_bullet(doc, "Confirms the person is physically present (liveness detection)")
add_bullet(doc, "Records attendance with timestamps and photo snapshots")
add_bullet(doc, "Provides a full management dashboard for administrators")
add_bullet(doc, "Gives employees self-service access to their own records")
add_bullet(doc, "Automatically marks absent employees at the end of each day")
add_bullet(doc, "Supports cloud backup and sync for multi-location deployments")

add_page_break(doc)

# ══════════════════════════════════════════════════════════════════════════════
# ░░░  SECTION 5 — OVERVIEW  ░░░
# ══════════════════════════════════════════════════════════════════════════════

add_h1(doc, "5.  Overview")

add_h2(doc, "5.1  System Architecture")
add_body(doc, "The system is built in three layers:", bold=True)

arch_text = """\
┌─────────────────────────────────────────────────────────────────┐
│                    ELECTRON SHELL (Desktop App)                  │
│  ┌─────────────────────────────┐  ┌────────────────────────────┐│
│  │   React.js Frontend (Vite)  │  │  Python Flask Backend      ││
│  │                             │◄─►  REST API on port 5000    ││
│  │  • Admin Panel              │  │                            ││
│  │  • Employee Panel           │  │  • Face Recognition        ││
│  │  • Attendance Scanner       │  │  • Liveness Detection      ││
│  │  • Reports & Charts         │  │  • Database Operations     ││
│  │  • Cloud Sync UI            │  │  • Email Service           ││
│  │  • Notice Board             │  │  • Sync Engine             ││
│  └─────────────────────────────┘  └────────────────────────────┘│
└─────────────────────────────────────────────────────────────────┘
              │                              │
              ▼                             ▼
    ┌──────────────────────┐    ┌───────────────────────┐
    │  Local SQLite DB     │    │  MySQL (Optional)      │
    │  (%APPDATA%\\Smart   │    │  (Cloud/LAN Server)    │
    │   Attendance\\data)  │    └───────────────────────┘
    └──────────────────────┘"""
add_code_block(doc, arch_text)

add_h2(doc, "5.2  Data Flow — Attendance Recording")
flow_text = """\
Webcam Frame
     │
     ▼
[Face Detection]──── No Face ──────────► "No Person Detected"
     │ Face Found
     ▼
[Office Hours Check]── After Exit Time─► "Office Already Closed"
     │ Within Hours
     ▼
[Face Recognition]──── Unknown ────────► "Unrecognized Employee"
     │ Matched (confidence ≥ 80%)
     ▼
[Liveness: Blink Check]─ Not Blinked ──► "Please Blink Eyes"
     │ Blinked ✓
     ▼
[Liveness: 5-Finger Gesture]─ Not OK ──► "Show All 5 Fingers"
     │ Gesture Verified ✓
     ▼
[Record Attendance] → Save to DB → Capture Photo → Trigger Sync
     │
     ▼
[Email Notification] → Send "Present" email to employee
     │
     ▼
"✓ Attendance Recorded — Welcome, [Employee Name]!" """
add_code_block(doc, flow_text)

add_h2(doc, "5.3  Module Map")
add_table(doc,
    ["Module", "File", "Responsibility"],
    [
        ["Flask Application",   "app.py (1,618 lines)",          "All REST API endpoints, face recognition engine, blink/gesture detection, PDF report generation"],
        ["Database Layer",      "database.py (662 lines)",        "DB abstraction for MySQL & SQLite, schema init, automatic migrations"],
        ["Employee Panel API",  "employee_routes.py (900 lines)", "Employee login, leave, movement, analytics, OTP, notices"],
        ["Email Service",       "email_service.py",               "SMTP email for OTP, absent/present notification emails"],
        ["Sync Manager",        "sync_manager.py",                "Cloud push/pull, token management, sync queue management"],
        ["Sync Worker",         "sync_worker.py",                 "Background daemon thread running sync every 15 minutes"],
        ["Backup Manager",      "backup_manager.py",              "ZIP snapshot creation, cloud upload and download/restore"],
        ["Analytics Engine",    "analytics_engine.py",            "Rule-based AI attendance, punctuality, and productivity score calculation"],
        ["Face Dataset Engine", "main.py (893 lines)",            "Standalone camera-based face dataset builder module"],
    ],
    col_widths=[1.6, 1.8, 3.0]
)

add_page_break(doc)

# ══════════════════════════════════════════════════════════════════════════════
# ░░░  SECTION 6 — SCOPE / DELIVERABLES  ░░░
# ══════════════════════════════════════════════════════════════════════════════

add_h1(doc, "6.  Scope / Deliverables")

# 6.1 Admin Panel
add_h2(doc, "6.1  Admin Panel — Features")
add_table(doc,
    ["Feature", "Description"],
    [
        ["Dashboard",               "Overview stats: total employees, today's present/absent count, recent activity"],
        ["Employee Registration",   "Register employees with webcam photo capture; validates that the photo contains a detectable face before saving"],
        ["Employee Management",     "View, edit, and delete employee records; update photos with face validation; ID change cascades to attendance records"],
        ["Attendance Scanner",      "Live webcam stream for real-time attendance recording with face-box overlay, blink counter, finger count display"],
        ["Attendance Records",      "Browse all attendance records with date filters; export to CSV or PDF report"],
        ["Leave Management",        "View all employee leave applications; approve/reject with admin remarks and timestamp"],
        ["Movement Management",     "View in-office movement requests; approve/reject; mark employees as returned from outside"],
        ["Reports",                 "Generate PDF and CSV attendance reports per employee or department using ReportLab"],
        ["Notice Board (Broadcast)","Create, view, and delete notices visible to all employees; triggers backup sync on publish"],
        ["Cloud Sync",              "View sync status, trigger manual sync, see pending/failed/conflict records"],
        ["Settings",                "Configure Entry Time, Exit Time; toggle automated email notifications on/off"],
        ["Email Logs",              "View all sent emails (present/absent/OTP) with timestamps and delivery status"],
        ["Admin Security",          "OTP-based admin password reset via registered email"],
    ],
    col_widths=[1.8, 4.6]
)

# 6.2 Employee Panel
add_h2(doc, "6.2  Employee Panel — Features")
add_table(doc,
    ["Feature", "Description"],
    [
        ["Employee Login",          "Secure login with bcrypt-hashed passwords; account lockout after 5 failed attempts"],
        ["Self Registration",       "Employee self-registration with profile setup (designation, department, mobile, profile photo)"],
        ["Personal Dashboard",      "Overview with today's attendance status and recent records"],
        ["My Attendance",           "View personal attendance history with date range filter"],
        ["Apply for Leave",         "Submit leave applications (type, start/end dates, reason); view application status and admin remarks"],
        ["Office Movement",         "Request permission to leave the office temporarily; view movement request history"],
        ["AI Analytics",            "Attendance Score, Punctuality Score, Productivity Score with AI-generated suggestions"],
        ["Notice Board",            "View notices and announcements broadcast by admin; notification bell indicator"],
        ["Profile Management",      "Update personal details, change password, update profile picture"],
        ["Forgot Password",         "OTP-based password reset via registered email (6-digit OTP, 5-min expiry)"],
    ],
    col_widths=[1.8, 4.6]
)

# 6.3 AI / CV
add_h2(doc, "6.3  Core AI / Computer Vision Features")
add_table(doc,
    ["Feature", "Technology", "Detail"],
    [
        ["Face Detection",          "face_recognition (dlib HOG)",          "Detects all faces in each webcam frame; scaled to 50% for speed"],
        ["Face Recognition",        "128-D embedding comparison",            "Matches against registered employee encodings; Euclidean distance tolerance = 0.5"],
        ["Confidence Score",        "Distance-to-percentage mapping",        "Distance 0.0 → 100%, distance 0.5 → 80%; displayed live on scanner"],
        ["Eye Blink Detection",     "MediaPipe FaceMesh (468 landmarks)",    "EAR (Eye Aspect Ratio) threshold = 0.24; requires minimum 1 complete blink"],
        ["Hand Gesture (5-Finger)", "MediaPipe Hands (21 landmarks)",        "Counts extended fingers per hand; requires exactly 5 fingers raised"],
        ["Multi-Face Guard",        "face_recognition",                      "Returns 'Multiple Faces Detected' if > 1 face found; blocks attendance"],
        ["Session Management",      "In-memory dict per session_id",         "Tracks blink counts across frames per individual scan session; auto-purged after 5 min idle"],
    ],
    col_widths=[1.7, 2.0, 2.7]
)

# 6.4 Security
add_h2(doc, "6.4  Security Features")
add_table(doc,
    ["Feature", "Detail"],
    [
        ["Admin Password Hashing",  "SHA-256 hashed (default credentials: admin / admin123)"],
        ["Employee Password",       "bcrypt hashed with salt using bcrypt.gensalt()"],
        ["Account Lockout",         "5 failed login attempts → account locked; remaining minutes shown"],
        ["Session Tokens",          "UUID-based in-memory tokens for employee sessions with 30-minute inactivity expiry"],
        ["OTP Password Reset",      "6-digit OTP delivered via email; valid for 5 minutes only"],
        ["Password Strength Rules", "Must satisfy: 8+ characters, uppercase, lowercase, digit, special character"],
        ["Liveness Detection",      "Eye blink + 5-finger gesture required — prevents photo-based spoofing"],
        ["Office Hours Guard",      "Attendance recording blocked entirely after the configured Exit Time (only when face detected)"],
    ],
    col_widths=[2.0, 4.4]
)

# 6.5 Database Schema
add_h2(doc, "6.5  Database Schema")
add_h3(doc, "Tables Overview")
add_table(doc,
    ["Table", "Purpose"],
    [
        ["employees",               "Core employee registry (ID, Name, Department, Email, Phone, Photo path)"],
        ["attendance",              "All attendance records — IN / OUT / Absent — with timestamps and captured photo path"],
        ["admins",                  "Admin accounts with SHA-256 hashed passwords and role field"],
        ["settings",                "System configuration (Entry Time, Exit Time, Emails Enabled flag)"],
        ["employee_profiles",       "Extended employee profile (username, designation, joining date, mobile, profile image)"],
        ["employee_leaves",         "Leave applications with full approval workflow (Status, Admin_Remarks, Approved_By, Approved_Date)"],
        ["office_movements",        "Active and historical in-office movement records (Exit_Time, Return_Time, Status)"],
        ["movement_requests",       "Employee movement permission requests awaiting admin approval"],
        ["notices",                 "Admin-broadcast notice records (Title, Message, Created_By, Created_Time)"],
        ["email_logs",              "Email notification audit trail (Employee_ID, Type, Sent_At, Status)"],
        ["sync_metadata",           "Cloud sync queue tracking (Table_Name, Record_ID, Action, Sync_Status, Last_Synced)"],
        ["analytics_cache",         "Cached AI analytics results per employee (scores, trend, suggestions, Last_Updated)"],
        ["login_security_tracking", "Failed login attempt counter and lockout timestamp per user"],
        ["user_devices",            "Device session tracking (Device_Type, Device_Name, Login_Time, Status)"],
    ],
    col_widths=[2.0, 4.4]
)

add_h3(doc, "Key SQL Schema")
add_code_block(doc, """\
-- Attendance Table
CREATE TABLE attendance (
    ID             INTEGER PRIMARY KEY AUTOINCREMENT,
    Employee_ID    VARCHAR(50),
    Name           VARCHAR(100),
    Date           DATE NOT NULL,
    Time           TIME NOT NULL,
    Status         VARCHAR(20) NOT NULL,   -- IN | OUT | IN_RETURN | Absent
    Captured_Image VARCHAR(255)            -- Absolute path to snapshot JPEG
);

-- Notices Table
CREATE TABLE notices (
    Notice_ID    INTEGER PRIMARY KEY AUTOINCREMENT,
    Title        VARCHAR(100) NOT NULL,
    Message      TEXT NOT NULL,
    Created_By   VARCHAR(50)  DEFAULT 'Admin',
    Created_Time DATETIME     DEFAULT CURRENT_TIMESTAMP
);

-- Settings Table
CREATE TABLE settings (
    ID             INT PRIMARY KEY,
    Entry_Time     TIME    NOT NULL,       -- e.g.  09:00:00
    Exit_Time      TIME    NOT NULL,       -- e.g.  17:00:00
    Emails_Enabled BOOLEAN DEFAULT 0
);

-- Sync Metadata Table
CREATE TABLE sync_metadata (
    ID          INTEGER PRIMARY KEY AUTOINCREMENT,
    Table_Name  VARCHAR(50),
    Record_ID   VARCHAR(50),
    Action      VARCHAR(20) DEFAULT 'Upload',   -- Upload | Download
    Sync_Status VARCHAR(20),                    -- Pending | Synced | Failed | Conflict
    Last_Synced DATETIME
);""")

# 6.6 REST API
add_h2(doc, "6.6  REST API Endpoints")
add_h3(doc, "Admin Endpoints (app.py)")
add_table(doc,
    ["Method", "Endpoint", "Description"],
    [
        ["GET",    "/api/health",                       "Backend health check — status, DB, models, version"],
        ["GET",    "/api/settings",                     "Read current office settings"],
        ["POST",   "/api/settings",                     "Update Entry Time, Exit Time, Email toggle"],
        ["POST",   "/api/register",                     "Register a new employee with face photo (base64)"],
        ["GET",    "/api/users",                        "Fetch all registered employees"],
        ["PUT",    "/api/user/update/<emp_id>",         "Update employee details and/or face photo"],
        ["DELETE", "/api/user/delete/<emp_id>",         "Delete employee record and their photo file"],
        ["POST",   "/api/attendance/process-frame",     "Process webcam frame: detect face, blink, gesture"],
        ["POST",   "/api/attendance/record",            "Record final attendance (IN / OUT toggle)"],
        ["GET",    "/api/attendance",                   "Fetch attendance records with optional date/employee filters"],
        ["GET",    "/api/reports/pdf",                  "Generate and download PDF attendance report"],
        ["GET",    "/api/email-logs",                   "Fetch email notification history (last 100)"],
        ["GET",    "/api/admin/leaves",                 "Fetch all employee leave applications with employee info"],
        ["POST",   "/api/admin/leaves/update",          "Approve or reject a leave application with remarks"],
        ["GET",    "/api/admin/movements",              "Fetch all movement requests and active movements"],
        ["POST",   "/api/admin/movements/update",       "Approve or reject a movement request"],
        ["POST",   "/api/admin/movements/return",       "Mark an employee as returned to office"],
        ["GET",    "/api/admin/sync/status",            "Get sync queue statistics and daemon status"],
        ["POST",   "/api/admin/sync/trigger",           "Manually trigger an immediate cloud sync"],
        ["GET",    "/api/admin/notices",                "Fetch all notices ordered by date"],
        ["POST",   "/api/admin/notices",                "Create a new notice (triggers backup + sync)"],
        ["DELETE", "/api/admin/notices/<notice_id>",    "Permanently delete a notice"],
        ["GET",    "/api/photo",                        "Serve an employee photo file from disk"],
    ],
    col_widths=[0.7, 2.6, 3.1]
)

add_h3(doc, "Employee Endpoints (employee_routes.py)")
add_table(doc,
    ["Method", "Endpoint", "Description"],
    [
        ["POST", "/api/employee/login",              "Employee login with lockout protection"],
        ["POST", "/api/employee/register",           "Employee self-registration"],
        ["GET",  "/api/employee/profile",            "Get own profile details (token required)"],
        ["PUT",  "/api/employee/profile/update",     "Update profile info and photo"],
        ["POST", "/api/employee/change-password",    "Change password (requires current password)"],
        ["GET",  "/api/employee/attendance",         "Get personal attendance history"],
        ["GET",  "/api/employee/leave",              "Get own leave applications"],
        ["POST", "/api/employee/leave/apply",        "Submit a new leave application"],
        ["GET",  "/api/employee/movement",           "Get own movement records"],
        ["POST", "/api/employee/movement/request",   "Submit a movement permission request"],
        ["GET",  "/api/employee/analytics",          "Fetch AI analytics (scores, trends, suggestions)"],
        ["GET",  "/api/employee/notices",            "Fetch all admin-broadcast notices (token required)"],
        ["POST", "/api/employee/forgot-password",    "Send 6-digit OTP to registered email"],
        ["POST", "/api/employee/verify-otp",         "Verify OTP code"],
        ["POST", "/api/employee/reset-password",     "Reset password after OTP verification"],
    ],
    col_widths=[0.7, 2.6, 3.1]
)

# 6.7 Tech Stack
add_h2(doc, "6.7  Tech Stack")
add_h3(doc, "Backend — Python Libraries")
add_table(doc,
    ["Library", "Version", "Purpose"],
    [
        ["Python",        "3.10+",      "Core backend language"],
        ["Flask",         "3.x",        "Lightweight REST API web framework"],
        ["Flask-CORS",    "Latest",     "Enable CORS for React frontend cross-origin requests"],
        ["face_recognition", "1.3.0",  "Face detection and 128-D embedding recognition (built on dlib)"],
        ["MediaPipe",     "0.10.x",    "FaceMesh (468 landmarks) and Hand detection (21 landmarks)"],
        ["OpenCV (cv2)",  "4.x",       "Image decoding, color conversion, frame processing"],
        ["NumPy",         "1.x",       "Numerical array operations for face distance calculations"],
        ["Pandas",        "2.x",       "Data manipulation for reports and AI analytics"],
        ["PyMySQL",       "1.x",       "MySQL database connector for cloud DB mode"],
        ["SQLite3",       "Built-in",  "Local fallback database (zero-config)"],
        ["bcrypt",        "4.x",       "Secure bcrypt password hashing for employee accounts"],
        ["ReportLab",     "4.x",       "PDF generation for attendance reports"],
        ["smtplib",       "Built-in",  "SMTP email sending (Gmail / custom SMTP server)"],
        ["pyttsx3",       "2.x",       "Text-to-speech voice feedback for scan events"],
        ["requests",      "2.x",       "HTTP client for cloud sync API calls"],
    ],
    col_widths=[1.6, 0.9, 3.9]
)

add_h3(doc, "Frontend — JavaScript Libraries")
add_table(doc,
    ["Library", "Version", "Purpose"],
    [
        ["React.js",         "19.x",   "UI component framework"],
        ["Vite",             "8.x",    "Frontend build tool and development server"],
        ["Vanilla CSS",      "—",      "Custom design system with glassmorphism dark theme"],
        ["JavaScript ES2024","—",      "Application logic"],
    ],
    col_widths=[1.6, 0.9, 3.9]
)

add_h3(doc, "Desktop — Electron Stack")
add_table(doc,
    ["Library", "Version", "Purpose"],
    [
        ["Electron",          "42.x",  "Wraps the web app as a Windows desktop application"],
        ["electron-builder",  "26.x",  "Creates NSIS installer and portable .exe executable"],
        ["electron-updater",  "6.x",   "Auto-update mechanism via GitHub releases"],
        ["concurrently",      "10.x",  "Runs Vite dev server and Electron process in parallel"],
        ["wait-on",           "9.x",   "Waits for Vite dev server before launching Electron"],
    ],
    col_widths=[1.6, 0.9, 3.9]
)

add_h3(doc, "Environment Configuration (.env)")
add_code_block(doc, """\
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=smart_attendance
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your_email@gmail.com
SMTP_PASS=your_app_password
CLOUD_API_URL=http://your-cloud-server:5001
ENV=production          # set to 'development' to enable mock emails""")

add_page_break(doc)

# ══════════════════════════════════════════════════════════════════════════════
# ░░░  SECTION 7 — PROJECT OUTPUT  ░░░
# ══════════════════════════════════════════════════════════════════════════════

add_h1(doc, "7.  Project Output")

add_h2(doc, "7.1  Deliverable Files")
add_table(doc,
    ["File", "Size", "Description"],
    [
        ["Smart Attend Setup 0.0.0.exe",  "~452 MB", "NSIS Windows Installer — recommended for distribution to other computers"],
        ["Smart Attend 0.0.0.exe",        "~452 MB", "Portable executable — runs without installation"],
        ["release/win-unpacked/",         "Folder",  "Extracted application directory (for advanced deployment)"],
        ["smart_attendance.db",           "Auto",    "Local SQLite database (auto-created at %APPDATA%\\SmartAttendance\\data\\)"],
    ],
    col_widths=[2.4, 0.8, 3.2]
)

add_h2(doc, "7.2  Key Functional Outputs")

add_h3(doc, "Attendance Recording Flow")
add_bullet(doc, "Employee walks in front of webcam")
add_bullet(doc, "System detects and identifies the face in real time using 128-D face embeddings")
add_bullet(doc, "After blink + 5-finger gesture verification, attendance is recorded as IN")
add_bullet(doc, "A snapshot JPEG is saved to captured_attendance/<Employee_Name>/")
add_bullet(doc, "An email is automatically sent to the employee confirming their presence")
add_bullet(doc, "If already marked IN and scans again → recorded as OUT (toggle logic)")

add_h3(doc, "Daily Absent Auto-Marking")
add_bullet(doc, "A background daemon thread runs every 60 seconds")
add_bullet(doc, "After the configured Exit Time (default 17:00), checks all employees without attendance that day")
add_bullet(doc, "Each absent employee is automatically inserted with Status = 'Absent'")
add_bullet(doc, "Absent email notifications are dispatched if email is enabled in settings")

add_h3(doc, "AI Analytics Output (Per Employee)")
add_table(doc,
    ["Metric", "Calculation", "Good Range"],
    [
        ["Attendance Score",    "% of days marked Present vs total working days",              "> 80%"],
        ["Punctuality Score",   "% of days arrived before 09:15 AM",                          "> 75%"],
        ["Productivity Score",  "Weighted: (Attendance × 0.6) + (Punctuality × 0.4) + 5",    "> 80%"],
        ["Attendance Trend",    "Excellent (>90%) / Stable (70–90%) / Declining (<70%)",      "Excellent"],
        ["Weekly Analysis",     "Natural language: present days this week + late/absent flags", "—"],
        ["Monthly Analysis",    "Natural language: present days in last 30 days",              "—"],
        ["AI Suggestions",      "Rule-based tips (e.g. 'Arrive before 9 AM')",                "—"],
    ],
    col_widths=[1.6, 3.0, 1.0]
)

add_h2(doc, "7.3  Application Screens")
add_table(doc,
    ["Screen", "Description"],
    [
        ["Admin Login",          "Secure login page with SHA-256 password check"],
        ["Admin Dashboard",      "Stats overview with employee count and today's summary cards"],
        ["Registration",         "Webcam capture form with live preview and face validation before saving"],
        ["Attendance Scanner",   "Real-time webcam feed with face-box overlay, blink counter, and finger count HUD"],
        ["Attendance Records",   "Searchable, filterable table with captured photo thumbnails"],
        ["Leave Management",     "Card-based leave application review with approve/reject actions"],
        ["Movement Management",  "Two-tab view: pending requests + active movements with 'Mark Returned' button"],
        ["Broadcast Notice",     "Rich text notice composer and chronological notice feed with delete button"],
        ["Cloud Sync Dashboard", "Sync statistics with manual trigger button and daemon status indicator"],
        ["Employee Login",       "Separate employee portal entry with lockout protection UI"],
        ["Employee Dashboard",   "Sidebar navigation with all employee features"],
        ["AI Analytics",         "Score display with weekly/monthly analysis and personalized suggestions"],
        ["Notice Board",         "Employee view of all admin-broadcast notices with timestamps"],
        ["Leave Application",    "Form to submit leave type, dates, and reason; history table below"],
        ["OTP Verification",     "6-digit OTP input screen with 5-minute countdown timer"],
        ["Reset Password",       "New password form with real-time strength indicator checklist"],
    ],
    col_widths=[1.8, 4.6]
)

add_page_break(doc)

# ══════════════════════════════════════════════════════════════════════════════
# ░░░  SECTION 8 — ISSUES  ░░░
# ══════════════════════════════════════════════════════════════════════════════

add_h1(doc, "8.  Issues")

add_h2(doc, "8.1  Technical Challenges Encountered and Resolved")
add_table(doc,
    ["Issue", "Root Cause", "Resolution"],
    [
        ["'Office Already Closed' on empty camera",
         "is_office_closed() was called before checking for face presence, so it triggered even when no person was in frame",
         "Moved the office-hours check to execute only after face_detected = True"],

        ["Cloud Sync daemon crash on startup",
         "SyncWorker constructor was called with interval=15 but the parameter is named fallback_interval",
         "Corrected constructor call to use fallback_interval=15"],

        ["Sync metadata SQL column error",
         "sync_metadata table was missing the Action column, causing queries to fail with column not found",
         "Added Action VARCHAR(20) DEFAULT 'Upload' in both CREATE TABLE and migrate_db() migrations"],

        ["push_sync() doing nothing",
         "The push_sync() method was missing entirely from the SyncManager class",
         "Implemented push_sync() which calls queue_unsynced_records() and triggers the daemon thread"],

        ["MySQL → SQLite placeholder incompatibility",
         "MySQL uses %s placeholders; SQLite requires ? — mixing caused syntax errors",
         "Added translate_query() function that automatically converts %s to ? when DB_TYPE is sqlite"],

        ["Face encodings fully reloaded on every update",
         "load_employee_encodings() was called on each edit, causing slow full re-scan of all employee photos",
         "Changed to in-place update: only the modified employee's encoding is replaced in the in-memory list"],

        ["Data files lost on app reinstall",
         "Files were saved to the project directory which gets overwritten during reinstallation",
         "All persistent data (DB, photos) redirected to %APPDATA%\\SmartAttendance\\data\\ on Windows"],

        ["Old local data not migrated",
         "Existing databases and photo folders were at local path; new installs used AppData path",
         "Added automatic migration on first launch: copies DB, Emp_img/, captured_attendance/ to new location"],

        ["Voice feedback blocking API thread",
         "pyttsx3 runs synchronously by default, freezing the Flask response while speaking",
         "Voice feedback runs in a separate daemon thread so it never blocks camera responses"],

        ["Session state memory leak",
         "Old verification sessions accumulating in session_states dict indefinitely",
         "Added clean_stale_sessions() to automatically purge sessions inactive for more than 5 minutes"],
    ],
    col_widths=[1.5, 2.3, 2.6]
)

add_h2(doc, "8.2  Known Limitations")
add_table(doc,
    ["Limitation", "Impact"],
    [
        ["Single camera only",            "Only one webcam can be active per installation; no multi-gate support yet"],
        ["No multi-site sync UI",         "Cloud sync pushes data but there is no UI to view remote branch data locally"],
        ["Masked faces not recognized",   "Employees wearing face masks are returned as 'Unknown'; no mask-detection fallback"],
        ["Large installer (~452 MB)",     "Full Python runtime + ML models + Node.js modules bundled; slow download on slow networks"],
        ["Windows only (current build)",  "The electron-builder target is Windows; macOS/Linux require separate build configurations"],
        ["No admin role tiers",           "All admins have full access; no read-only or department-restricted admin role exists"],
    ],
    col_widths=[2.0, 4.4]
)

add_page_break(doc)

# ══════════════════════════════════════════════════════════════════════════════
# ░░░  SECTION 9 — FUTURE FEATURES  ░░░
# ══════════════════════════════════════════════════════════════════════════════

add_h1(doc, "9.  Future Features / Future Improvements")

add_h2(doc, "9.1  Short-Term Improvements")
add_table(doc,
    ["Feature", "Description"],
    [
        ["Multi-Camera Support",     "Allow selection of multiple USB cameras for multi-gate/multi-entry deployments"],
        ["Shift Management",         "Support multiple shifts (Morning, Afternoon, Night) with different Entry/Exit times per shift"],
        ["Overtime Tracking",        "Automatically calculate overtime hours if employee stays past the configured Exit Time"],
        ["Mobile Companion App",     "React Native app for employees to view attendance, leaves, and notices on their phones"],
        ["Offline Sync Queue",       "When cloud is unreachable, queue all sync operations locally and auto-retry on reconnect"],
        ["Dark / Light Theme Toggle","Allow users to switch between dark glassmorphism and bright light theme"],
    ],
    col_widths=[1.8, 4.6]
)

add_h2(doc, "9.2  Medium-Term Features")
add_table(doc,
    ["Feature", "Description"],
    [
        ["Multi-Tenant Architecture", "Allow multiple organizations to use the cloud backend with fully isolated data"],
        ["Real-Time WebSocket Feed",  "Push live attendance events to the admin dashboard without polling"],
        ["Attendance Policies",       "Define grace periods, half-day rules, and late penalties per department"],
        ["QR Code Fallback",          "Secondary attendance method using employee QR codes when face recognition fails"],
        ["HR Integration",            "Export attendance data to external HR/payroll systems via CSV or HRMS API"],
        ["Mask Detection Alert",      "Alert admin when an employee is wearing a mask and cannot be auto-recognized"],
    ],
    col_widths=[1.8, 4.6]
)

add_h2(doc, "9.3  Long-Term / Advanced Features")
add_table(doc,
    ["Feature", "Description"],
    [
        ["Deep Learning Upgrade",    "Replace dlib face_recognition with Transformer-based model (ArcFace / InsightFace) for higher accuracy"],
        ["Emotion Detection",        "Detect employee mood at entry for workplace wellness and mental health tracking"],
        ["Crowd Counting",           "Count total people in camera frame for office capacity management and safety compliance"],
        ["Voice Biometrics",         "Add voice recognition as a secondary liveness verification factor"],
        ["Auto-Update Mechanism",    "Fully activate the electron-updater module for seamless silent background app updates via GitHub"],
        ["Linux / macOS Build",      "Package the application for Linux (AppImage) and macOS (DMG) targets"],
        ["Cloud-First Mode",         "Run the entire Flask backend on a cloud server with Electron as a thin client"],
    ],
    col_widths=[1.8, 4.6]
)

add_page_break(doc)

# ══════════════════════════════════════════════════════════════════════════════
# ░░░  SECTION 10 — CONCLUSION  ░══
# ══════════════════════════════════════════════════════════════════════════════

add_h1(doc, "10.  Conclusion")
doc.add_paragraph()

add_body(doc, (
    "The Smart Attendance System successfully delivers a complete, production-ready employee attendance "
    "management solution that leverages artificial intelligence and computer vision to automate a "
    "traditionally manual and error-prone process."
))

add_body(doc, "The system achieves all of its primary objectives:", bold=True)
objectives = [
    "Reliable Face Recognition — 128-dimensional face embeddings with configurable tolerance provide accurate employee identification even across varying lighting conditions.",
    "Anti-Spoofing — Multi-layer liveness detection (eye blink + 5-finger gesture) prevents unauthorized attendance recording using photographs.",
    "Full Management Suite — Admin and Employee panels covering attendance, leaves, movements, notices, analytics, and reports in a single integrated system.",
    "Automated Operations — Daily absent marking, email notifications, and cloud sync all run without any manual intervention.",
    "Resilient Data Layer — Dual-database support (MySQL primary + SQLite fallback) ensures the system works in any environment without reconfiguration.",
    "Portable Desktop App — Packaged as a standalone Windows installer requiring no technical setup by end users.",
]
for obj in objectives:
    add_bullet(doc, "✓  " + obj)

doc.add_paragraph()
add_body(doc, (
    "The project demonstrates how modern web technologies (React.js, Flask, Electron) can be combined "
    "with AI/ML libraries (face_recognition, MediaPipe) to build powerful, intelligent desktop applications "
    "that solve real-world business problems efficiently and economically."
))
add_body(doc, (
    "The system has been tested end-to-end — from employee registration to attendance recording, leave "
    "approval, and cloud synchronization — and is ready for deployment in small to medium-sized organizations "
    "requiring an affordable, hardware-free biometric attendance solution."
))

add_page_break(doc)

# ══════════════════════════════════════════════════════════════════════════════
# ░░░  SECTION 11 — REFERENCES  ░░░
# ══════════════════════════════════════════════════════════════════════════════

add_h1(doc, "11.  References")

add_h2(doc, "11.1  Libraries & Frameworks")
add_table(doc,
    ["Library / Framework", "Reference URL"],
    [
        ["face_recognition (ageitgey)", "https://github.com/ageitgey/face_recognition"],
        ["dlib (King, D.E.)",           "http://dlib.net/"],
        ["MediaPipe (Google)",          "https://developers.google.com/mediapipe"],
        ["OpenCV",                      "https://opencv.org/"],
        ["Flask",                       "https://flask.palletsprojects.com/"],
        ["Flask-CORS",                  "https://flask-cors.readthedocs.io/"],
        ["React.js",                    "https://react.dev/"],
        ["Vite",                        "https://vitejs.dev/"],
        ["Electron",                    "https://www.electronjs.org/"],
        ["electron-builder",            "https://www.electron.build/"],
        ["PyMySQL",                     "https://pymysql.readthedocs.io/"],
        ["bcrypt",                      "https://pypi.org/project/bcrypt/"],
        ["ReportLab",                   "https://www.reportlab.com/docs/reportlab-userguide.pdf"],
        ["pyttsx3",                     "https://pypi.org/project/pyttsx3/"],
        ["Pandas",                      "https://pandas.pydata.org/"],
        ["NumPy",                       "https://numpy.org/"],
    ],
    col_widths=[2.2, 4.2]
)

add_h2(doc, "11.2  Research Papers & Concepts")
add_table(doc,
    ["Topic", "Reference"],
    [
        ["Eye Aspect Ratio (EAR) for Blink Detection",
         "Soukupová, T. & Čech, J. (2016). Real-Time Eye Blink Detection using Facial Landmarks. CVWW 2016."],
        ["Face Recognition using Deep Learning",
         "Taigman, Y. et al. (2014). DeepFace: Closing the Gap to Human-Level Performance in Face Verification. CVPR 2014."],
        ["Liveness Detection / Anti-Spoofing",
         "Boulkenafet, Z. et al. (2016). Face Anti-Spoofing Using Texture Analysis. ICPR 2016."],
        ["MediaPipe FaceMesh",
         "Kartynnik, Y. et al. (2019). Real-time Facial Surface Geometry from Monocular Video. CVPR Workshop 2019."],
    ],
    col_widths=[2.2, 4.2]
)

add_h2(doc, "11.3  Development Tools")
add_table(doc,
    ["Tool", "Purpose"],
    [
        ["Visual Studio Code",  "Primary code editor"],
        ["Git",                 "Version control system"],
        ["GitHub",              "Remote repository hosting (manasrana220-ux/Smart-Attendance-System)"],
        ["Windows PowerShell",  "Build commands and deployment scripts"],
        ["NSIS",                "Windows installer packaging (invoked via electron-builder)"],
        ["SQLite Browser",      "Database inspection and verification during development"],
        ["Postman",             "REST API endpoint testing"],
    ],
    col_widths=[2.2, 4.2]
)

# Footer note
doc.add_paragraph()
footer_para = doc.add_paragraph()
footer_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = footer_para.add_run("─" * 60)
run.font.color.rgb = MID_GRAY

credit = doc.add_paragraph()
credit.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = credit.add_run("End of Documentation  ·  Smart Attendance System v1.0.0  ·  © 2026 Manas Rana. All Rights Reserved.")
r.font.size      = Pt(9)
r.font.italic    = True
r.font.color.rgb = DARK_GRAY

# ─── Save ──────────────────────────────────────────────────────────────────────
doc.save(OUTPUT_PATH)
print(f"[SUCCESS] Word document saved to:\n  {OUTPUT_PATH}")
