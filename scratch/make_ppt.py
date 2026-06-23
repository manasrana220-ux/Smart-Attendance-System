"""
Smart Attendance System — Professional PowerPoint Generator
Creates a 14-slide presentation with dark glassmorphism theme.
"""

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt
import os

OUT_PATH = r"c:\Users\ASUS\OneDrive\Desktop\Smart_Attedance\Smart_Attendance_Presentation.pptx"
ICON_PATH = r"c:\Users\ASUS\OneDrive\Desktop\Smart_Attedance\frontend\public\favicon.png"

# ── Colour palette ────────────────────────────────────────────────────────────
NAVY       = RGBColor(0x0D, 0x0D, 0x2B)   # deep dark navy (slide bg)
DARK_CARD  = RGBColor(0x16, 0x16, 0x3A)   # card/panel background
ACCENT     = RGBColor(0x00, 0x78, 0xD4)   # Microsoft blue
ACCENT2    = RGBColor(0x00, 0xBC, 0xF2)   # light cyan accent
WHITE      = RGBColor(0xFF, 0xFF, 0xFF)
LIGHT_GRAY = RGBColor(0xCC, 0xD6, 0xE8)
GREEN      = RGBColor(0x10, 0xC0, 0x5A)
YELLOW     = RGBColor(0xFF, 0xC0, 0x00)
PINK       = RGBColor(0xE0, 0x40, 0x8A)

SLIDE_W = Inches(13.33)
SLIDE_H = Inches(7.5)

prs = Presentation()
prs.slide_width  = SLIDE_W
prs.slide_height = SLIDE_H

BLANK = prs.slide_layouts[6]   # completely blank layout

# ── Helper: solid background ──────────────────────────────────────────────────
def set_bg(slide, color: RGBColor):
    from pptx.oxml.ns import qn
    from lxml import etree
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color

# ── Helper: add rectangle ─────────────────────────────────────────────────────
def add_rect(slide, l, t, w, h, fill_color=None, line_color=None, line_w=0):
    shape = slide.shapes.add_shape(
        1,  # MSO_SHAPE_TYPE.RECTANGLE
        Inches(l), Inches(t), Inches(w), Inches(h)
    )
    if fill_color:
        shape.fill.solid()
        shape.fill.fore_color.rgb = fill_color
    else:
        shape.fill.background()
    if line_color and line_w > 0:
        shape.line.color.rgb = line_color
        shape.line.width = Pt(line_w)
    else:
        shape.line.fill.background()
    return shape

# ── Helper: add text box ──────────────────────────────────────────────────────
def add_text(slide, text, l, t, w, h,
             font_size=18, bold=False, italic=False,
             color=WHITE, align=PP_ALIGN.LEFT,
             wrap=True, font_name="Segoe UI"):
    txBox = slide.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    txBox.word_wrap = wrap
    tf = txBox.text_frame
    tf.word_wrap = wrap
    p  = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.size   = Pt(font_size)
    run.font.bold   = bold
    run.font.italic = italic
    run.font.color.rgb  = color
    run.font.name   = font_name
    return txBox

# ── Helper: add multi-line text frame ─────────────────────────────────────────
def add_textframe(slide, lines, l, t, w, h,
                  font_size=14, bold=False, color=WHITE,
                  align=PP_ALIGN.LEFT, font_name="Segoe UI", line_spacing=1.2):
    from pptx.util import Pt
    txBox = slide.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    txBox.word_wrap = True
    tf = txBox.text_frame
    tf.word_wrap = True
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        run = p.add_run()
        run.text = line
        run.font.size  = Pt(font_size)
        run.font.bold  = bold
        run.font.color.rgb = color
        run.font.name  = font_name
    return txBox

# ── Helper: accent bar at top ─────────────────────────────────────────────────
def add_top_bar(slide, color=ACCENT):
    add_rect(slide, 0, 0, 13.33, 0.08, fill_color=color)

# ── Helper: slide number ──────────────────────────────────────────────────────
def add_slide_num(slide, num, total=14):
    add_text(slide, f"{num} / {total}", 12.3, 7.15, 0.8, 0.28,
             font_size=9, color=LIGHT_GRAY, align=PP_ALIGN.RIGHT)

# ── Helper: logo on slide ─────────────────────────────────────────────────────
def add_logo(slide, l=12.6, t=0.12, size=0.6):
    if os.path.exists(ICON_PATH):
        slide.shapes.add_picture(ICON_PATH, Inches(l), Inches(t), Inches(size), Inches(size))

# ── Helper: bullet card ───────────────────────────────────────────────────────
def card(slide, title, bullets, l, t, w, h,
         card_color=DARK_CARD, title_color=ACCENT2, bullet_color=WHITE,
         title_size=15, bullet_size=12.5):
    r = add_rect(slide, l, t, w, h, fill_color=card_color, line_color=ACCENT, line_w=0.8)
    add_text(slide, title, l+0.15, t+0.12, w-0.3, 0.35,
             font_size=title_size, bold=True, color=title_color)
    bullet_lines = ["  •  " + b for b in bullets]
    add_textframe(slide, bullet_lines, l+0.15, t+0.5, w-0.3, h-0.65,
                  font_size=bullet_size, color=bullet_color)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 1 — TITLE SLIDE
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
set_bg(s, NAVY)
add_top_bar(s, ACCENT)

# Gradient-like bottom bar
add_rect(s, 0, 6.9, 13.33, 0.6, fill_color=RGBColor(0x00, 0x3A, 0x6B))

# Big title
add_text(s, "SMART ATTENDANCE SYSTEM", 1.0, 1.5, 11.33, 1.3,
         font_size=44, bold=True, color=WHITE, align=PP_ALIGN.CENTER)

# Subtitle
add_text(s, "AI-Powered Face Recognition with Liveness Detection & Cloud Sync",
         1.5, 2.95, 10.33, 0.65, font_size=18, italic=True,
         color=ACCENT2, align=PP_ALIGN.CENTER)

# Divider line
add_rect(s, 3.5, 3.75, 6.33, 0.04, fill_color=ACCENT)

# Info line
add_text(s, "Version 1.0.0   |   Desktop Application   |   Windows",
         2.5, 3.95, 8.33, 0.45, font_size=13, color=LIGHT_GRAY, align=PP_ALIGN.CENTER)

# Tech tags
for i, (label, col) in enumerate([("Python", ACCENT), ("React.js", ACCENT2),
                                    ("Electron", GREEN), ("face_recognition", YELLOW),
                                    ("MediaPipe", PINK)]):
    x = 1.8 + i * 2.0
    add_rect(s, x, 4.6, 1.7, 0.42, fill_color=col)
    add_text(s, label, x, 4.62, 1.7, 0.38, font_size=12, bold=True,
             color=RGBColor(0,0,0), align=PP_ALIGN.CENTER)

# Developer
add_text(s, "Developed by: Manas Rana  |  June 2026",
         2.0, 7.05, 9.33, 0.35, font_size=11, color=LIGHT_GRAY, align=PP_ALIGN.CENTER)

add_logo(s)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 2 — AGENDA / TABLE OF CONTENTS
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
set_bg(s, NAVY)
add_top_bar(s)

add_text(s, "Agenda", 0.5, 0.15, 6, 0.55, font_size=28, bold=True, color=WHITE)
add_rect(s, 0.5, 0.78, 1.5, 0.05, fill_color=ACCENT)
add_logo(s); add_slide_num(s, 2)

agenda = [
    ("01", "Introduction & Problem Statement"),
    ("02", "System Overview & Architecture"),
    ("03", "Key Features — Admin Panel"),
    ("04", "Key Features — Employee Panel"),
    ("05", "AI / Face Recognition Engine"),
    ("06", "Database & API"),
    ("07", "Security Features"),
    ("08", "Cloud Sync & Email"),
    ("09", "Attendance Flow"),
    ("10", "Tech Stack"),
    ("11", "Project Output & Results"),
    ("12", "Issues & Solutions"),
    ("13", "Future Improvements"),
    ("14", "Conclusion"),
]
cols = [agenda[:7], agenda[7:]]
for ci, col_items in enumerate(cols):
    for ri, (num, title) in enumerate(col_items):
        lx = 0.5 + ci * 6.5
        ly = 1.0 + ri * 0.82
        add_rect(s, lx, ly, 0.55, 0.6, fill_color=ACCENT)
        add_text(s, num, lx, ly+0.05, 0.55, 0.5,
                 font_size=15, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
        add_rect(s, lx+0.55, ly, 5.6, 0.6, fill_color=DARK_CARD, line_color=ACCENT, line_w=0.5)
        add_text(s, title, lx+0.7, ly+0.1, 5.3, 0.45, font_size=13, color=WHITE)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 3 — INTRODUCTION / PROBLEM STATEMENT
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
set_bg(s, NAVY)
add_top_bar(s)
add_text(s, "Introduction & Problem Statement", 0.5, 0.15, 10, 0.55, font_size=26, bold=True, color=WHITE)
add_rect(s, 0.5, 0.78, 2.8, 0.05, fill_color=ACCENT)
add_logo(s); add_slide_num(s, 3)

# Problem card
card(s, "The Problem with Traditional Attendance",
     ["Paper registers are prone to errors and buddy punching",
      "RFID/card systems require expensive hardware setup",
      "No real-time visibility of who is present/absent",
      "No automated absent notifications to HR/employees",
      "Manual compilation is time-consuming and error-prone"],
     0.5, 1.0, 6.0, 3.2, card_color=RGBColor(0x1A, 0x08, 0x25))

# Solution card
card(s, "Our Solution",
     ["Webcam-based AI face recognition — zero hardware cost",
      "Multi-layer liveness detection (blink + 5-finger gesture)",
      "Real-time attendance dashboard for admins",
      "Automated daily absent marking + email notifications",
      "Cloud sync for multi-location deployments"],
     6.8, 1.0, 6.0, 3.2, card_color=RGBColor(0x05, 0x1F, 0x10), title_color=GREEN)

# Quote
add_rect(s, 0.5, 4.4, 12.33, 0.85, fill_color=DARK_CARD, line_color=ACCENT2, line_w=1.0)
add_text(s, '"Replace paper registers with an AI system that identifies employees instantly, '
          'confirms they are real, and records their attendance — automatically."',
         0.8, 4.48, 11.8, 0.75, font_size=13, italic=True, color=ACCENT2, align=PP_ALIGN.CENTER)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 4 — SYSTEM ARCHITECTURE
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
set_bg(s, NAVY)
add_top_bar(s)
add_text(s, "System Overview & Architecture", 0.5, 0.15, 10, 0.55, font_size=26, bold=True, color=WHITE)
add_rect(s, 0.5, 0.78, 2.8, 0.05, fill_color=ACCENT)
add_logo(s); add_slide_num(s, 4)

# Electron wrapper box
add_rect(s, 0.4, 0.95, 12.5, 5.7, fill_color=None, line_color=ACCENT, line_w=1.5)
add_text(s, "ELECTRON DESKTOP SHELL", 0.6, 0.92, 4, 0.35, font_size=10, bold=True, color=ACCENT)

# React box
add_rect(s, 0.6, 1.25, 5.5, 2.8, fill_color=RGBColor(0x05, 0x18, 0x35), line_color=ACCENT2, line_w=1.0)
add_text(s, "React.js Frontend (Vite)", 0.8, 1.3, 4, 0.4, font_size=13, bold=True, color=ACCENT2)
for i, t in enumerate(["Admin Panel", "Employee Panel", "Attendance Scanner",
                         "Reports & Analytics", "Cloud Sync UI", "Notice Board"]):
    add_text(s, "▸  " + t, 0.85, 1.75+i*0.37, 4.5, 0.35, font_size=11, color=WHITE)

# Flask box
add_rect(s, 7.2, 1.25, 5.5, 2.8, fill_color=RGBColor(0x0F, 0x25, 0x0F), line_color=GREEN, line_w=1.0)
add_text(s, "Python Flask Backend (Port 5000)", 7.4, 1.3, 5.0, 0.4, font_size=13, bold=True, color=GREEN)
for i, t in enumerate(["Face Recognition Engine", "Liveness Detection", "Database Operations",
                         "Email Service (SMTP)", "Cloud Sync Worker", "Background Scheduler"]):
    add_text(s, "▸  " + t, 7.45, 1.75+i*0.37, 4.5, 0.35, font_size=11, color=WHITE)

# Arrow between
add_text(s, "◄──────►", 5.9, 2.4, 1.5, 0.5, font_size=16, bold=True, color=ACCENT2, align=PP_ALIGN.CENTER)
add_text(s, "REST API", 5.85, 2.85, 1.6, 0.35, font_size=9, color=LIGHT_GRAY, align=PP_ALIGN.CENTER)

# DB boxes
add_rect(s, 0.6, 4.3, 3.8, 1.0, fill_color=RGBColor(0x1A, 0x12, 0x05), line_color=YELLOW, line_w=1.0)
add_text(s, "SQLite (Local DB)", 0.85, 4.35, 3.0, 0.4, font_size=12, bold=True, color=YELLOW)
add_text(s, "%APPDATA%\\SmartAttendance\\data\\", 0.85, 4.75, 3.5, 0.45, font_size=9.5, color=LIGHT_GRAY)

add_rect(s, 5.0, 4.3, 3.8, 1.0, fill_color=RGBColor(0x1A, 0x05, 0x05), line_color=PINK, line_w=1.0)
add_text(s, "MySQL (Cloud - Optional)", 5.2, 4.35, 3.4, 0.4, font_size=12, bold=True, color=PINK)
add_text(s, "Cloud / LAN Server Sync", 5.2, 4.75, 3.4, 0.45, font_size=9.5, color=LIGHT_GRAY)

add_rect(s, 9.4, 4.3, 3.1, 1.0, fill_color=RGBColor(0x05, 0x1A, 0x1A), line_color=ACCENT2, line_w=1.0)
add_text(s, "Email (SMTP)", 9.6, 4.35, 2.7, 0.4, font_size=12, bold=True, color=ACCENT2)
add_text(s, "Absent / Present / OTP", 9.6, 4.75, 2.7, 0.45, font_size=9.5, color=LIGHT_GRAY)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 5 — ADMIN PANEL FEATURES
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
set_bg(s, NAVY)
add_top_bar(s)
add_text(s, "Key Features — Admin Panel", 0.5, 0.15, 10, 0.55, font_size=26, bold=True, color=WHITE)
add_rect(s, 0.5, 0.78, 2.5, 0.05, fill_color=ACCENT)
add_logo(s); add_slide_num(s, 5)

admin_features = [
    ("Dashboard",        "Real-time stats: total employees,\ntoday's present/absent count"),
    ("Registration",     "Webcam capture with live preview;\nface validated before saving"),
    ("Attendance Scanner","Live camera with face-box overlay,\nblink counter, finger count HUD"),
    ("Leave Management", "View, approve/reject employee\nleave applications with remarks"),
    ("Movement Mgmt.",   "Approve out-of-office movements;\nmark employees as returned"),
    ("Reports",          "Generate PDF & CSV attendance\nreports by employee/department"),
    ("Notice Board",     "Broadcast notices & announcements\nto all employees instantly"),
    ("Cloud Sync",       "View sync queue, trigger manual\nsync, monitor daemon status"),
]
for i, (title, desc) in enumerate(admin_features):
    col = i % 4
    row = i // 4
    lx = 0.3 + col * 3.2
    ly = 1.05 + row * 2.85
    r = add_rect(s, lx, ly, 3.0, 2.55, fill_color=DARK_CARD, line_color=ACCENT, line_w=0.8)
    add_text(s, title, lx+0.15, ly+0.12, 2.7, 0.42, font_size=13, bold=True, color=ACCENT2)
    add_rect(s, lx+0.1, ly+0.56, 2.8, 0.03, fill_color=ACCENT)
    add_text(s, desc, lx+0.15, ly+0.68, 2.7, 1.7, font_size=11.5, color=LIGHT_GRAY)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 6 — EMPLOYEE PANEL FEATURES
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
set_bg(s, NAVY)
add_top_bar(s)
add_text(s, "Key Features — Employee Panel", 0.5, 0.15, 10, 0.55, font_size=26, bold=True, color=WHITE)
add_rect(s, 0.5, 0.78, 2.5, 0.05, fill_color=ACCENT)
add_logo(s); add_slide_num(s, 6)

emp_features = [
    ("My Dashboard",      "Today's attendance status,\nleave balance overview"),
    ("My Attendance",     "Full personal attendance\nhistory with date filters"),
    ("Apply for Leave",   "Submit leave applications;\ntrack approval status live"),
    ("Office Movement",   "Request out-of-office\npermission with reason"),
    ("AI Analytics",      "Attendance Score, Punctuality\nScore, AI suggestions"),
    ("Notice Board",      "View admin-broadcast notices\nwith notification bell"),
    ("Profile Mgmt.",     "Update personal details,\nchange password, update photo"),
    ("Forgot Password",   "OTP-based secure reset\nvia registered email address"),
]
for i, (title, desc) in enumerate(emp_features):
    col = i % 4
    row = i // 4
    lx = 0.3 + col * 3.2
    ly = 1.05 + row * 2.85
    add_rect(s, lx, ly, 3.0, 2.55, fill_color=DARK_CARD, line_color=GREEN, line_w=0.8)
    add_text(s, title, lx+0.15, ly+0.12, 2.7, 0.42, font_size=13, bold=True, color=GREEN)
    add_rect(s, lx+0.1, ly+0.56, 2.8, 0.03, fill_color=GREEN)
    add_text(s, desc, lx+0.15, ly+0.68, 2.7, 1.7, font_size=11.5, color=LIGHT_GRAY)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 7 — AI / FACE RECOGNITION ENGINE
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
set_bg(s, NAVY)
add_top_bar(s)
add_text(s, "AI / Face Recognition Engine", 0.5, 0.15, 10, 0.55, font_size=26, bold=True, color=WHITE)
add_rect(s, 0.5, 0.78, 2.5, 0.05, fill_color=ACCENT)
add_logo(s); add_slide_num(s, 7)

ai_items = [
    (ACCENT,  "Face Detection",      "dlib HOG detector\nFrame resized to 50% for speed\nMulti-face detection guard"),
    (ACCENT2, "Face Recognition",    "128-D face embeddings\nEuclidean distance matching\nTolerance = 0.5, Confidence shown live"),
    (GREEN,   "Eye Blink Detection", "MediaPipe FaceMesh\n468 facial landmarks\nEAR threshold = 0.24 | Min 1 blink"),
    (YELLOW,  "Hand Gesture",        "MediaPipe Hands\n21 hand landmarks per hand\nRequires exactly 5 fingers raised"),
    (PINK,    "Session Management",  "UUID session per scan\nTracks blinks across frames\nAuto-purged after 5 min idle"),
    (ACCENT,  "Confidence Score",    "Distance 0.0 → 100%\nDistance 0.5 → 80%\nDisplayed as live percentage bar"),
]
for i, (col, title, desc) in enumerate(ai_items):
    row = i // 3
    c   = i %  3
    lx  = 0.3 + c * 4.3
    ly  = 1.05 + row * 2.9
    add_rect(s, lx, ly, 4.05, 2.6, fill_color=DARK_CARD, line_color=col, line_w=1.2)
    add_rect(s, lx, ly, 4.05, 0.45, fill_color=col)
    add_text(s, title, lx+0.15, ly+0.04, 3.7, 0.38, font_size=13.5, bold=True,
             color=RGBColor(0,0,0) if col == YELLOW else WHITE)
    desc_lines = desc.split("\n")
    for di, dl in enumerate(desc_lines):
        add_text(s, "•  " + dl, lx+0.15, ly+0.6+di*0.62, 3.7, 0.55, font_size=12, color=LIGHT_GRAY)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 8 — DATABASE & API
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
set_bg(s, NAVY)
add_top_bar(s)
add_text(s, "Database & REST API", 0.5, 0.15, 10, 0.55, font_size=26, bold=True, color=WHITE)
add_rect(s, 0.5, 0.78, 2.5, 0.05, fill_color=ACCENT)
add_logo(s); add_slide_num(s, 8)

# Left: DB tables
add_rect(s, 0.4, 1.0, 5.8, 5.9, fill_color=DARK_CARD, line_color=ACCENT, line_w=1.0)
add_text(s, "Database Tables (SQLite / MySQL)", 0.6, 1.05, 5.2, 0.45, font_size=14, bold=True, color=ACCENT2)
db_tables = [
    ("employees",              "Core employee registry"),
    ("attendance",             "All IN/OUT/Absent records"),
    ("settings",               "Entry/Exit time, email toggle"),
    ("employee_profiles",      "Username, designation, photo"),
    ("employee_leaves",        "Leave applications + approval"),
    ("office_movements",       "Exit/Return tracking"),
    ("notices",                "Admin broadcast messages"),
    ("sync_metadata",          "Cloud sync queue tracking"),
    ("email_logs",             "Email audit trail"),
    ("login_security_tracking","Failed login + lockout"),
]
for i, (tbl, desc) in enumerate(db_tables):
    bg = RGBColor(0x10, 0x10, 0x38) if i % 2 == 0 else DARK_CARD
    add_rect(s, 0.45, 1.55+i*0.42, 5.7, 0.4, fill_color=bg)
    add_text(s, tbl, 0.6, 1.58+i*0.42, 2.5, 0.35, font_size=10.5, bold=True, color=YELLOW)
    add_text(s, desc, 3.1, 1.58+i*0.42, 2.8, 0.35, font_size=10.5, color=LIGHT_GRAY)

# Right: Key endpoints
add_rect(s, 6.5, 1.0, 6.4, 5.9, fill_color=DARK_CARD, line_color=GREEN, line_w=1.0)
add_text(s, "Key REST API Endpoints", 6.7, 1.05, 5.8, 0.45, font_size=14, bold=True, color=GREEN)
endpoints = [
    ("POST", "/api/register",                   "Register employee with photo"),
    ("POST", "/api/attendance/process-frame",    "Process webcam frame"),
    ("POST", "/api/attendance/record",           "Record final attendance"),
    ("GET",  "/api/reports/pdf",                 "Download PDF report"),
    ("POST", "/api/admin/leaves/update",         "Approve/reject leave"),
    ("GET",  "/api/admin/notices",               "Fetch all notices"),
    ("POST", "/api/admin/sync/trigger",          "Trigger cloud sync"),
    ("POST", "/api/employee/login",              "Employee login + lockout"),
    ("POST", "/api/employee/forgot-password",    "Send OTP to email"),
    ("GET",  "/api/employee/analytics",          "AI analytics & scores"),
]
for i, (method, path, desc) in enumerate(endpoints):
    col = ACCENT if method == "GET" else (GREEN if method == "POST" else PINK)
    add_rect(s, 6.55, 1.55+i*0.42, 0.55, 0.38, fill_color=col)
    add_text(s, method, 6.55, 1.57+i*0.42, 0.55, 0.34,
             font_size=9, bold=True, color=RGBColor(0,0,0), align=PP_ALIGN.CENTER)
    add_text(s, path, 7.15, 1.58+i*0.42, 2.5, 0.34, font_size=9.5, bold=True, color=WHITE)
    add_text(s, desc, 9.7, 1.58+i*0.42, 3.0, 0.34, font_size=9.5, color=LIGHT_GRAY)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 9 — SECURITY FEATURES
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
set_bg(s, NAVY)
add_top_bar(s)
add_text(s, "Security Features", 0.5, 0.15, 10, 0.55, font_size=26, bold=True, color=WHITE)
add_rect(s, 0.5, 0.78, 1.8, 0.05, fill_color=ACCENT)
add_logo(s); add_slide_num(s, 9)

security = [
    (ACCENT,  "🔑", "Password Hashing",     "Admin: SHA-256\nEmployee: bcrypt with salt"),
    (GREEN,   "🛡️", "Account Lockout",       "5 failed attempts → account\nlocked, remaining time shown"),
    (YELLOW,  "📧", "OTP Reset",             "6-digit OTP via email\nExpires in 5 minutes"),
    (PINK,    "👁️", "Liveness Detection",    "Eye blink (EAR < 0.24)\n+ 5-finger gesture required"),
    (ACCENT2, "🔐", "Session Tokens",        "UUID tokens, 30-min expiry\nPer-request validation"),
    (ACCENT,  "⏰", "Office Hours Guard",    "Attendance blocked after\nExit Time (face must be detected)"),
    (GREEN,   "💪", "Password Strength",     "8+ chars, uppercase, lowercase,\ndigit, special character"),
    (YELLOW,  "🧹", "Session Cleanup",       "Stale verification sessions\npurged after 5 min idle"),
]
for i, (col, icon, title, desc) in enumerate(security):
    row = i // 4
    c   = i %  4
    lx  = 0.3 + c * 3.2
    ly  = 1.05 + row * 2.9
    add_rect(s, lx, ly, 3.0, 2.6, fill_color=DARK_CARD, line_color=col, line_w=1.0)
    add_text(s, icon + "  " + title, lx+0.15, ly+0.12, 2.7, 0.45, font_size=13, bold=True, color=col)
    add_rect(s, lx+0.1, ly+0.58, 2.8, 0.03, fill_color=col)
    add_text(s, desc, lx+0.15, ly+0.72, 2.7, 1.7, font_size=12, color=LIGHT_GRAY)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 10 — CLOUD SYNC & EMAIL
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
set_bg(s, NAVY)
add_top_bar(s)
add_text(s, "Cloud Sync & Email Notifications", 0.5, 0.15, 10, 0.55, font_size=26, bold=True, color=WHITE)
add_rect(s, 0.5, 0.78, 2.8, 0.05, fill_color=ACCENT)
add_logo(s); add_slide_num(s, 10)

# Left: Cloud sync
add_rect(s, 0.4, 1.0, 6.1, 5.8, fill_color=DARK_CARD, line_color=ACCENT2, line_w=1.0)
add_text(s, "Cloud Sync Engine", 0.6, 1.08, 5.5, 0.45, font_size=15, bold=True, color=ACCENT2)
sync_points = [
    "SyncWorker thread runs every 15 minutes in background",
    "Scans attendance, employees, movements tables for unsynced records",
    "Pushes records to CLOUD_API_URL (configurable in .env)",
    "Status tracked per record: Pending / Synced / Failed / Conflict",
    "Admin can view sync stats and trigger manual sync instantly",
    "Full DB backup can be exported as ZIP and uploaded to cloud",
    "Pull sync downloads remote records and merges with local DB",
    "All sync activity logged with timestamps in sync_metadata table",
]
for i, pt in enumerate(sync_points):
    add_text(s, "▸  " + pt, 0.6, 1.65+i*0.58, 5.7, 0.52, font_size=11.5, color=WHITE)

# Right: Email
add_rect(s, 6.8, 1.0, 6.0, 5.8, fill_color=DARK_CARD, line_color=YELLOW, line_w=1.0)
add_text(s, "Email Notification System", 7.0, 1.08, 5.5, 0.45, font_size=15, bold=True, color=YELLOW)
email_items = [
    ("✅  Present Email",    "Sent immediately when attendance\nis recorded by face recognition"),
    ("❌  Absent Email",     "Sent at end of day (after Exit Time)\nfor all employees with no record"),
    ("🔐  OTP Email",        "Triggered by 'Forgot Password'\naction; 6-digit code, 5-min expiry"),
    ("📋  Email Logs",       "Full audit trail in email_logs table\nwith employee, type, status, time"),
    ("⚙️  SMTP Config",      "Gmail or custom SMTP server\nconfigured via .env file variables"),
]
for i, (title, desc) in enumerate(email_items):
    ly = 1.65 + i * 1.02
    add_rect(s, 7.0, ly, 5.5, 0.9, fill_color=RGBColor(0x10, 0x10, 0x30), line_color=YELLOW, line_w=0.5)
    add_text(s, title, 7.15, ly+0.04, 4.8, 0.35, font_size=12, bold=True, color=YELLOW)
    add_text(s, desc, 7.15, ly+0.4, 5.2, 0.45, font_size=10.5, color=LIGHT_GRAY)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 11 — ATTENDANCE FLOW
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
set_bg(s, NAVY)
add_top_bar(s)
add_text(s, "Attendance Recording Flow", 0.5, 0.15, 10, 0.55, font_size=26, bold=True, color=WHITE)
add_rect(s, 0.5, 0.78, 2.5, 0.05, fill_color=ACCENT)
add_logo(s); add_slide_num(s, 11)

steps = [
    (ACCENT,  "1",  "Webcam\nCapture",      "Camera captures frame\nand sends to API"),
    (ACCENT2, "2",  "Face\nDetection",      "dlib HOG detects all\nfaces in the frame"),
    (GREEN,   "3",  "Office Hours\nCheck",  "Validates current time\nis within work hours"),
    (YELLOW,  "4",  "Face\nRecognition",    "128-D embedding matched\nto registered employees"),
    (PINK,    "5",  "Blink\nVerification",  "MediaPipe confirms\neye blink (EAR < 0.24)"),
    (ACCENT,  "6",  "Gesture\nVerification","5-finger gesture\ndetected and confirmed"),
    (GREEN,   "7",  "Record\nAttendance",   "DB insert + photo\nsaved + sync triggered"),
    (ACCENT2, "8",  "Email\nNotification",  "Present email sent\nto the employee"),
]
for i, (col, num, step, desc) in enumerate(steps):
    lx = 0.3 + i * 1.6
    # Step box
    add_rect(s, lx, 1.15, 1.45, 1.3, fill_color=col)
    add_text(s, num, lx, 1.2, 1.45, 0.5, font_size=22, bold=True,
             color=RGBColor(0,0,0) if col == YELLOW else WHITE, align=PP_ALIGN.CENTER)
    add_text(s, step, lx, 1.72, 1.45, 0.65, font_size=11, bold=True,
             color=RGBColor(0,0,0) if col == YELLOW else WHITE, align=PP_ALIGN.CENTER)
    # Arrow
    if i < 7:
        add_text(s, "►", lx+1.45, 1.6, 0.15, 0.4, font_size=13, color=ACCENT2, align=PP_ALIGN.CENTER)
    # Description card
    add_rect(s, lx, 2.7, 1.45, 1.3, fill_color=DARK_CARD, line_color=col, line_w=0.8)
    add_text(s, desc, lx+0.08, 2.76, 1.32, 1.18, font_size=10, color=LIGHT_GRAY, align=PP_ALIGN.CENTER)

# Failure paths
add_text(s, "Failure Exits:", 0.3, 4.2, 2.0, 0.4, font_size=12, bold=True, color=PINK)
fails = ["No face detected → 'No Person'", "After Exit Time → 'Office Closed'",
         "Unknown face → 'Unrecognized'", "No blink → 'Please Blink Eyes'",
         "No 5 fingers → 'Show All Fingers'", "Multiple faces → 'Multiple Detected'"]
for i, f in enumerate(fails):
    add_text(s, "✗  " + f, 0.3 + (i//3)*6.0, 4.65 + (i%3)*0.55, 5.5, 0.48,
             font_size=11, color=PINK)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 12 — TECH STACK
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
set_bg(s, NAVY)
add_top_bar(s)
add_text(s, "Technology Stack", 0.5, 0.15, 10, 0.55, font_size=26, bold=True, color=WHITE)
add_rect(s, 0.5, 0.78, 2.0, 0.05, fill_color=ACCENT)
add_logo(s); add_slide_num(s, 12)

categories = [
    ("Backend — Python", ACCENT, [
        "Python 3.10+",  "Flask 3.x",  "face_recognition 1.3.0",
        "MediaPipe 0.10", "OpenCV 4.x", "PyMySQL 1.x",
        "SQLite3 (built-in)", "bcrypt 4.x", "ReportLab 4.x",
        "pyttsx3 2.x", "pandas 2.x", "numpy 1.x",
    ]),
    ("Frontend — JavaScript", ACCENT2, [
        "React.js 19.x", "Vite 8.x",
        "Vanilla CSS", "JavaScript ES2024",
        "Custom Glassmorphism UI", "",
    ]),
    ("Desktop — Electron", GREEN, [
        "Electron 42.x", "electron-builder 26.x",
        "electron-updater 6.x", "concurrently 10.x",
        "wait-on 9.x", "",
    ]),
    ("Tools", YELLOW, [
        "Git + GitHub", "VS Code",
        "NSIS (Installer)", "SQLite Browser",
        "Postman (API testing)", "",
    ]),
]
for ci, (cat, col, items) in enumerate(categories):
    lx = 0.3 + ci * 3.25
    add_rect(s, lx, 1.0, 3.05, 0.48, fill_color=col)
    add_text(s, cat, lx+0.1, 1.05, 2.85, 0.38, font_size=12, bold=True,
             color=RGBColor(0,0,0) if col == YELLOW else WHITE)
    add_rect(s, lx, 1.48, 3.05, 5.3, fill_color=DARK_CARD, line_color=col, line_w=0.8)
    for ii, item in enumerate(items):
        if item:
            bg = RGBColor(0x10,0x10,0x38) if ii%2==0 else DARK_CARD
            add_rect(s, lx+0.05, 1.55+ii*0.77, 2.95, 0.7, fill_color=bg)
            add_text(s, item, lx+0.18, 1.6+ii*0.77, 2.75, 0.55, font_size=11.5, color=WHITE)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 13 — ISSUES & SOLUTIONS
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
set_bg(s, NAVY)
add_top_bar(s)
add_text(s, "Issues Encountered & Solutions", 0.5, 0.15, 10, 0.55, font_size=26, bold=True, color=WHITE)
add_rect(s, 0.5, 0.78, 2.8, 0.05, fill_color=ACCENT)
add_logo(s); add_slide_num(s, 13)

issues = [
    ("Office Closed Warning on Empty Cam",
     "is_office_closed() called before face detection",
     "Check moved to execute only after face_detected = True"),
    ("Cloud Sync Crash on Startup",
     "SyncWorker constructor used wrong parameter name",
     "Fixed constructor call to use fallback_interval=15"),
    ("Sync Metadata SQL Error",
     "sync_metadata table missing the Action column",
     "Added Action column in CREATE TABLE & migrate_db()"),
    ("push_sync() Doing Nothing",
     "push_sync() method was missing from SyncManager",
     "Implemented push_sync() to queue records & notify daemon"),
    ("MySQL / SQLite Incompatibility",
     "MySQL uses %s; SQLite requires ? placeholders",
     "Added translate_query() auto-converter in database.py"),
    ("Voice Feedback Blocking API",
     "pyttsx3 runs synchronously, freezing Flask thread",
     "Voice feedback moved to separate daemon thread"),
]
for i, (title, problem, solution) in enumerate(issues):
    row = i // 2
    col = i %  2
    lx  = 0.3 + col * 6.55
    ly  = 1.0  + row * 2.1
    add_rect(s, lx, ly, 6.3, 1.95, fill_color=DARK_CARD, line_color=ACCENT, line_w=0.8)
    add_text(s, "⚠  " + title, lx+0.15, ly+0.08, 5.9, 0.38, font_size=12, bold=True, color=YELLOW)
    add_rect(s, lx+0.1, ly+0.5, 5.2, 0.34, fill_color=RGBColor(0x30, 0x08, 0x08))
    add_text(s, "Problem: " + problem, lx+0.2, ly+0.52, 5.8, 0.3, font_size=10, color=PINK)
    add_rect(s, lx+0.1, ly+0.88, 5.2, 0.34, fill_color=RGBColor(0x05, 0x25, 0x10))
    add_text(s, "Fix: " + solution, lx+0.2, ly+0.9, 5.8, 0.3, font_size=10, color=GREEN)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 14 — FUTURE IMPROVEMENTS
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
set_bg(s, NAVY)
add_top_bar(s)
add_text(s, "Future Improvements", 0.5, 0.15, 10, 0.55, font_size=26, bold=True, color=WHITE)
add_rect(s, 0.5, 0.78, 2.0, 0.05, fill_color=ACCENT)
add_logo(s); add_slide_num(s, 14)

future = [
    (ACCENT,  "Short Term",   [
        "Multi-camera support for multi-gate deployments",
        "Shift management (Morning / Afternoon / Night)",
        "Overtime hours auto-calculation",
        "Dark / Light theme toggle",
        "Offline sync queue with auto-retry on reconnect",
    ]),
    (GREEN,   "Medium Term",  [
        "Real-time WebSocket attendance dashboard",
        "QR code fallback when face recognition fails",
        "Attendance policies (grace period, half-day rules)",
        "HR/Payroll system export (CSV, HRMS API)",
        "Mask detection alert for unrecognized employees",
    ]),
    (PINK,    "Long Term",    [
        "ArcFace / InsightFace deep learning upgrade",
        "Mobile companion app (React Native)",
        "Voice biometrics as secondary liveness factor",
        "Emotion detection for workplace wellness",
        "Linux (AppImage) and macOS (DMG) builds",
    ]),
]
for ci, (col, label, items) in enumerate(future):
    lx = 0.4 + ci * 4.3
    add_rect(s, lx, 1.0, 4.05, 0.5, fill_color=col)
    add_text(s, label, lx+0.15, 1.05, 3.7, 0.38, font_size=14, bold=True,
             color=RGBColor(0,0,0) if col==YELLOW else WHITE)
    add_rect(s, lx, 1.5, 4.05, 4.9, fill_color=DARK_CARD, line_color=col, line_w=1.0)
    for ii, item in enumerate(items):
        add_rect(s, lx+0.1, 1.62+ii*0.87, 3.85, 0.78, fill_color=RGBColor(0x10, 0x10, 0x30))
        add_text(s, "›  " + item, lx+0.25, 1.68+ii*0.87, 3.6, 0.65, font_size=11.5, color=WHITE)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 15 — CONCLUSION / THANK YOU
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
set_bg(s, NAVY)
add_top_bar(s, ACCENT)
add_rect(s, 0, 6.9, 13.33, 0.6, fill_color=RGBColor(0x00, 0x3A, 0x6B))
add_logo(s)

add_text(s, "Conclusion", 1.0, 0.85, 11.33, 0.7, font_size=32, bold=True,
         color=WHITE, align=PP_ALIGN.CENTER)
add_rect(s, 4.0, 1.65, 5.33, 0.05, fill_color=ACCENT)

# Achievement checkmarks
achievements = [
    "Reliable Face Recognition using 128-D embeddings with configurable tolerance",
    "Anti-Spoofing via multi-layer liveness detection (blink + 5-finger gesture)",
    "Full Management Suite — attendance, leave, movement, notices, analytics",
    "Automated Operations — daily absent marking, email notifications, cloud sync",
    "Resilient Data Layer — MySQL primary with automatic SQLite fallback",
    "Portable Desktop App — single Windows installer, no technical setup needed",
]
for i, ach in enumerate(achievements):
    add_rect(s, 1.5, 1.95+i*0.68, 0.52, 0.52, fill_color=GREEN)
    add_text(s, "✓", 1.5, 1.95+i*0.68, 0.52, 0.52, font_size=14, bold=True,
             color=WHITE, align=PP_ALIGN.CENTER)
    add_text(s, ach, 2.15, 1.98+i*0.68, 9.8, 0.5, font_size=12.5, color=WHITE)

add_rect(s, 0.5, 6.1, 12.33, 0.6, fill_color=DARK_CARD, line_color=ACCENT2, line_w=0.8)
add_text(s,
         "Smart Attendance System v1.0.0  •  Manas Rana  •  June 2026  •  manasrana220-ux/Smart-Attendance-System",
         0.5, 6.12, 12.33, 0.55, font_size=11, italic=True, color=LIGHT_GRAY, align=PP_ALIGN.CENTER)

add_text(s, "Thank You!", 3.0, 6.85, 7.33, 0.5, font_size=16, bold=True,
         color=WHITE, align=PP_ALIGN.CENTER)

# ── Save ──────────────────────────────────────────────────────────────────────
prs.save(OUT_PATH)
print(f"[SUCCESS] Presentation saved to:\n  {OUT_PATH}")
print(f"  Slides: 15  |  Size: {os.path.getsize(OUT_PATH):,} bytes")
