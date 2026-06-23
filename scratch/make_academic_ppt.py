"""
Smart Attendance System — Academic PPT Generator
Format: Title → Abstract → Content → Scope/Variables → Output (Screenshots)
"""

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.oxml.ns import qn
from lxml import etree
import os, copy

# ── Output / asset paths ──────────────────────────────────────────────────────
OUT_PATH  = r"c:\Users\ASUS\OneDrive\Desktop\Smart_Attedance\Smart_Attendance_Academic_PPT.pptx"
BG_IMG    = r"C:\Users\ASUS\.gemini\antigravity-ide\brain\2d9e34e0-9bca-4c09-a1b6-6c478f6db5f7\ppt_background_1782150216015.png"
ICON_PATH = r"c:\Users\ASUS\OneDrive\Desktop\Smart_Attedance\frontend\public\favicon.png"
SS_DIR    = r"C:\Users\ASUS\.gemini\antigravity-ide\brain\2d9e34e0-9bca-4c09-a1b6-6c478f6db5f7"

SCREENSHOTS = {
    "Admin Settings":     os.path.join(SS_DIR, "media__1780822042170.png"),
    "Register Employee":  os.path.join(SS_DIR, "media__1780822071479.png"),
    "Office Movement":    os.path.join(SS_DIR, "media__1781845397541.png"),
    "Attendance Scanner": os.path.join(SS_DIR, "media__1782058083743.png"),
    "Devices & Security": os.path.join(SS_DIR, "media__1782045224333.png"),
}

# ── Colours ────────────────────────────────────────────────────────────────────
NAVY    = RGBColor(0x0D, 0x0D, 0x2B)
ACCENT  = RGBColor(0x00, 0x78, 0xD4)
ACCENT2 = RGBColor(0x00, 0xBC, 0xF2)
WHITE   = RGBColor(0xFF, 0xFF, 0xFF)
LGRAY   = RGBColor(0xCC, 0xD6, 0xE8)
GREEN   = RGBColor(0x10, 0xC0, 0x5A)
YELLOW  = RGBColor(0xFF, 0xC0, 0x00)
PINK    = RGBColor(0xE0, 0x40, 0x8A)
DARK    = RGBColor(0x16, 0x16, 0x3A)
SBLUE   = RGBColor(0x00, 0x3A, 0x6B)

prs = Presentation()
prs.slide_width  = Inches(13.33)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]

# ── Helpers ────────────────────────────────────────────────────────────────────
def add_bg(slide, img_path):
    """Full-slide background image."""
    pic = slide.shapes.add_picture(img_path,
          Inches(0), Inches(0), Inches(13.33), Inches(7.5))
    # Move to back
    slide.shapes._spTree.remove(pic._element)
    slide.shapes._spTree.insert(2, pic._element)

def solid_bg(slide, color: RGBColor):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color

def rect(slide, l, t, w, h, fill=None, line=None, lw=0, alpha=None):
    s = slide.shapes.add_shape(1, Inches(l), Inches(t), Inches(w), Inches(h))
    if fill:
        s.fill.solid()
        s.fill.fore_color.rgb = fill
    else:
        s.fill.background()
    if line and lw:
        s.line.color.rgb = line
        s.line.width = Pt(lw)
    else:
        s.line.fill.background()
    return s

def txt(slide, text, l, t, w, h, sz=14, bold=False, italic=False,
        color=WHITE, align=PP_ALIGN.LEFT, font="Calibri", wrap=True):
    tb = slide.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    tb.word_wrap = wrap
    tf = tb.text_frame
    tf.word_wrap = wrap
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = text
    r.font.size = Pt(sz)
    r.font.bold = bold
    r.font.italic = italic
    r.font.color.rgb = color
    r.font.name = font
    return tb

def multiline(slide, lines, l, t, w, h, sz=13, bold=False,
              color=WHITE, align=PP_ALIGN.LEFT, font="Calibri", spacing=1.15):
    tb = slide.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    tb.word_wrap = True
    tf = tb.text_frame
    tf.word_wrap = True
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        r = p.add_run()
        r.text = line
        r.font.size = Pt(sz)
        r.font.bold = bold
        r.font.color.rgb = color
        r.font.name = font
    return tb

def logo(slide, l=12.55, t=0.1, sz=0.68):
    if os.path.exists(ICON_PATH):
        slide.shapes.add_picture(ICON_PATH, Inches(l), Inches(t), Inches(sz), Inches(sz))

def slide_num(slide, n, total):
    txt(slide, f"{n} / {total}", 12.5, 7.2, 0.7, 0.25,
        sz=9, color=LGRAY, align=PP_ALIGN.RIGHT)

def header_bar(slide, title, subtitle=""):
    """Translucent dark header with left accent stripe."""
    rect(slide, 0, 0, 13.33, 1.05, fill=RGBColor(0x05, 0x05, 0x20))
    rect(slide, 0, 0, 0.06, 1.05, fill=ACCENT)
    txt(slide, title, 0.2, 0.08, 10, 0.52, sz=28, bold=True, color=WHITE, font="Calibri")
    if subtitle:
        txt(slide, subtitle, 0.2, 0.62, 10, 0.38, sz=13, italic=True, color=ACCENT2, font="Calibri")

def section_label(slide, text, x, y, w=4.0, color=ACCENT):
    rect(slide, x, y, w, 0.04, fill=color)
    txt(slide, text, x, y-0.32, w, 0.3, sz=12, bold=True, color=color, font="Calibri")

TOTAL = 9

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 1 — TITLE
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
add_bg(s, BG_IMG)

# Top accent ribbon
rect(s, 0, 0, 13.33, 0.08, fill=ACCENT)
# Bottom ribbon
rect(s, 0, 7.3, 13.33, 0.2, fill=SBLUE)

# Centre card
rect(s, 1.8, 0.85, 9.73, 5.8, fill=RGBColor(0x06, 0x06, 0x1E))
rect(s, 1.8, 0.85, 9.73, 0.07, fill=ACCENT)   # card top line

# Project name (big)
txt(s, "SMART ATTENDANCE SYSTEM", 1.9, 1.05, 9.53, 1.1,
    sz=38, bold=True, color=WHITE, align=PP_ALIGN.CENTER, font="Calibri")

# Sub-tagline
txt(s, "AI-Powered Face Recognition with Liveness Detection & Cloud Sync",
    1.9, 2.2, 9.53, 0.55, sz=15, italic=True, color=ACCENT2,
    align=PP_ALIGN.CENTER, font="Calibri")

rect(s, 3.5, 2.9, 6.33, 0.04, fill=ACCENT)

# Info table inside card
info_rows = [
    ("Student Name",     "Manas Kumar Rana"),
    ("Guide Name",       "Sambit Subhasish Sahu"),
    ("Institution",      "OCAC (Odisha Computer Application Centre)"),
    ("Project Name",     "Smart Attendance System"),
    ("Technology",       "Python  ·  Flask  ·  React.js  ·  Electron  ·  MediaPipe"),
]
for i, (label, value) in enumerate(info_rows):
    bg = RGBColor(0x0A, 0x0A, 0x28) if i % 2 == 0 else RGBColor(0x06, 0x06, 0x1E)
    rect(s, 1.85, 3.08+i*0.52, 9.63, 0.5, fill=bg)
    txt(s, label, 2.05, 3.13+i*0.52, 2.8, 0.42, sz=12, bold=True,
        color=ACCENT2, font="Calibri")
    txt(s, value, 4.85, 3.13+i*0.52, 6.5, 0.42, sz=12,
        color=WHITE, font="Calibri")

# Footer
txt(s, "June  2026", 0.3, 7.3, 3, 0.18, sz=9, color=LGRAY, font="Calibri")
txt(s, "Version 1.0.0", 10.5, 7.3, 2.5, 0.18, sz=9, color=LGRAY,
    align=PP_ALIGN.RIGHT, font="Calibri")

logo(s)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 2 — ABSTRACT
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
add_bg(s, BG_IMG)
header_bar(s, "Abstract", "Overview of the Smart Attendance System project")
logo(s); slide_num(s, 2, TOTAL)

abstract_paras = [
    "The Smart Attendance System is a fully integrated, AI-powered desktop application that automates "
    "employee attendance management using real-time facial recognition through a standard webcam — "
    "eliminating the need for expensive biometric hardware.",

    "The system uses 128-dimensional face embeddings (via dlib/face_recognition) to identify registered "
    "employees, and enforces multi-layer liveness detection — including Eye Aspect Ratio (EAR) based "
    "blink detection using MediaPipe FaceMesh (468 landmarks) and a 5-finger gesture via MediaPipe "
    "Hands — to prevent photo-based spoofing attacks.",

    "It is packaged as a Windows desktop application using Electron (wrapping a React.js frontend and "
    "Python Flask REST API backend), with a local SQLite database and optional MySQL cloud "
    "synchronisation. The system includes automated daily absent marking with email notifications, "
    "leave and movement management, AI-driven analytics, and a full admin and employee portal.",
]
for i, para in enumerate(abstract_paras):
    rect(s, 0.5, 1.25+i*1.92, 12.33, 1.75, fill=DARK)
    rect(s, 0.5, 1.25+i*1.92, 0.05, 1.75, fill=ACCENT if i==0 else ACCENT2 if i==1 else GREEN)
    txt(s, para, 0.75, 1.35+i*1.92, 11.9, 1.55, sz=13, color=WHITE,
        font="Calibri", wrap=True)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 3 — TABLE OF CONTENTS
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
add_bg(s, BG_IMG)
header_bar(s, "Content", "Table of Contents")
logo(s); slide_num(s, 3, TOTAL)

toc = [
    ("01", "Abstract",          "High-level project overview and goals"),
    ("02", "Introduction",      "Problem statement, motivation, and objectives"),
    ("03", "System Architecture","Technology stack and system design"),
    ("04", "Core Features",     "Admin panel, employee panel, and AI engine"),
    ("05", "Scope & Variables", "Project scope, deliverables, and configuration"),
    ("06", "Database & API",    "Schema design and REST endpoint reference"),
    ("07", "Security",          "Authentication, liveness detection, data protection"),
    ("08", "Project Output",    "Application screenshots and live demonstration"),
    ("09", "Conclusion",        "Summary, achievements, and future improvements"),
]
for i, (num, title, desc) in enumerate(toc):
    row = i % 5
    col = i // 5
    lx = 0.4 + col * 6.55
    ly = 1.15 + row * 1.2

    rect(s, lx, ly, 0.65, 0.85, fill=ACCENT if col == 0 else ACCENT2)
    txt(s, num, lx, ly+0.12, 0.65, 0.62, sz=17, bold=True, color=WHITE, align=PP_ALIGN.CENTER, font="Calibri")

    rect(s, lx+0.65, ly, 5.65, 0.85, fill=DARK)
    txt(s, title, lx+0.8, ly+0.06, 4.8, 0.38, sz=13.5, bold=True, color=WHITE, font="Calibri")
    txt(s, desc,  lx+0.8, ly+0.46, 5.2, 0.34, sz=10.5, color=LGRAY, font="Calibri")

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 4 — INTRODUCTION
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
add_bg(s, BG_IMG)
header_bar(s, "Introduction", "Problem Statement · Motivation · Objectives")
logo(s); slide_num(s, 4, TOTAL)

# Left col
rect(s, 0.4, 1.18, 6.05, 5.85, fill=DARK)
rect(s, 0.4, 1.18, 6.05, 0.42, fill=PINK)
txt(s, "⚠  Problem Statement", 0.55, 1.21, 5.7, 0.36, sz=13, bold=True, color=WHITE, font="Calibri")
problems = [
    "Paper registers allow 'buddy punching' — one employee marks for another",
    "RFID/card systems require costly hardware installation and maintenance",
    "No real-time visibility of who is present or absent during office hours",
    "Manual data compilation is error-prone and time-consuming for HR",
    "No automated system for daily absent notifications to employees",
    "Traditional methods cannot detect spoofing (using a photo of an employee)",
]
for i, p in enumerate(problems):
    rect(s, 0.45, 1.68+i*0.77, 5.95, 0.7, fill=RGBColor(0x20, 0x08, 0x15) if i%2==0 else DARK)
    txt(s, "✗  " + p, 0.6, 1.74+i*0.77, 5.7, 0.58, sz=11.5, color=RGBColor(0xFF,0xAA,0xBB), font="Calibri", wrap=True)

# Right col
rect(s, 6.75, 1.18, 6.15, 5.85, fill=DARK)
rect(s, 6.75, 1.18, 6.15, 0.42, fill=GREEN)
txt(s, "✅  Our Solution & Objectives", 6.9, 1.21, 5.8, 0.36, sz=13, bold=True, color=WHITE, font="Calibri")
solutions = [
    "Standard webcam only — zero additional hardware cost required",
    "128-D face embedding recognition to identify employees in real time",
    "Multi-layer liveness: eye blink (EAR) + 5-finger gesture detection",
    "Admin & Employee dashboards with full attendance management",
    "Automated daily absent marking + email notifications via SMTP",
    "Cloud sync to MySQL for multi-branch organisations",
    "Installable Windows desktop app — no technical setup for end users",
]
for i, sol in enumerate(solutions):
    rect(s, 6.8, 1.68+i*0.77, 6.05, 0.7, fill=RGBColor(0x05, 0x20, 0x10) if i%2==0 else DARK)
    txt(s, "✓  " + sol, 6.95, 1.74+i*0.77, 5.8, 0.58, sz=11.5, color=RGBColor(0xAA,0xFF,0xCC), font="Calibri", wrap=True)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 5 — SYSTEM ARCHITECTURE
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
add_bg(s, BG_IMG)
header_bar(s, "System Architecture", "Technology Stack · Component Design")
logo(s); slide_num(s, 5, TOTAL)

# Tech stack row
stack = [
    ("Python 3.10+\nFlask 3.x",        ACCENT,  "Backend API"),
    ("React.js 19\nVite 8.x",           ACCENT2, "Frontend UI"),
    ("Electron 42\nNSIS Installer",     GREEN,   "Desktop Shell"),
    ("face_recognition\nMediaPipe",     YELLOW,  "AI / CV Engine"),
    ("SQLite / MySQL\nSMTP Email",       PINK,    "Data & Notify"),
]
for i, (label, col, sublabel) in enumerate(stack):
    lx = 0.35 + i * 2.57
    rect(s, lx, 1.18, 2.4, 0.35, fill=col)
    txt(s, sublabel, lx, 1.2, 2.4, 0.3, sz=11, bold=True,
        color=RGBColor(0,0,0) if col==YELLOW else WHITE, align=PP_ALIGN.CENTER, font="Calibri")
    rect(s, lx, 1.53, 2.4, 0.9, fill=DARK)
    txt(s, label, lx+0.08, 1.58, 2.24, 0.82, sz=12, bold=True,
        color=col, align=PP_ALIGN.CENTER, font="Calibri")

# Architecture diagram boxes
# Electron outer
rect(s, 0.3, 2.65, 12.73, 4.1, fill=None, line=ACCENT, lw=1.2)
txt(s, "ELECTRON DESKTOP SHELL", 0.45, 2.62, 5, 0.25, sz=9, bold=True, color=ACCENT, font="Calibri")

# React
rect(s, 0.5, 2.85, 5.5, 3.55, fill=RGBColor(0x03, 0x12, 0x28), line=ACCENT2, lw=0.8)
txt(s, "React.js Frontend", 0.7, 2.9, 4.5, 0.38, sz=12, bold=True, color=ACCENT2, font="Calibri")
for ii, item in enumerate(["Admin Dashboard", "Employee Portal", "Attendance Scanner",
                             "Reports & Analytics", "Notice Board", "Cloud Sync UI"]):
    txt(s, "▸ " + item, 0.75, 3.35+ii*0.35, 4.5, 0.32, sz=11, color=WHITE, font="Calibri")

# Flask
rect(s, 7.2, 2.85, 5.5, 3.55, fill=RGBColor(0x04, 0x16, 0x04), line=GREEN, lw=0.8)
txt(s, "Python Flask Backend", 7.4, 2.9, 4.8, 0.38, sz=12, bold=True, color=GREEN, font="Calibri")
for ii, item in enumerate(["Face Recognition (dlib)", "Blink & Gesture Detection",
                             "Attendance Logic", "Email Notifications",
                             "Cloud Sync Worker", "PDF Report Generator"]):
    txt(s, "▸ " + item, 7.45, 3.35+ii*0.35, 4.8, 0.32, sz=11, color=WHITE, font="Calibri")

# Arrow
txt(s, "◄──REST API──►", 5.75, 3.9, 1.7, 0.45, sz=10, bold=True, color=ACCENT2, align=PP_ALIGN.CENTER, font="Calibri")
txt(s, "Port 5000", 5.85, 4.35, 1.5, 0.3, sz=9, color=LGRAY, align=PP_ALIGN.CENTER, font="Calibri")

# DB boxes
rect(s, 0.3, 6.82, 4.0, 0.38, fill=RGBColor(0x18, 0x10, 0x03), line=YELLOW, lw=0.6)
txt(s, "SQLite  —  Local Storage (%APPDATA%\\SmartAttendance)", 0.5, 6.86, 3.8, 0.3, sz=9.5, color=YELLOW, font="Calibri")
rect(s, 4.6, 6.82, 3.8, 0.38, fill=RGBColor(0x18, 0x03, 0x10), line=PINK, lw=0.6)
txt(s, "MySQL  —  Optional Cloud/LAN Sync", 4.75, 6.86, 3.6, 0.3, sz=9.5, color=PINK, font="Calibri")
rect(s, 8.7, 6.82, 4.0, 0.38, fill=RGBColor(0x03, 0x15, 0x18), line=ACCENT2, lw=0.6)
txt(s, "SMTP Email  —  Gmail / Custom Server", 8.85, 6.86, 3.8, 0.3, sz=9.5, color=ACCENT2, font="Calibri")

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 6 — SCOPE / VARIABLES
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
add_bg(s, BG_IMG)
header_bar(s, "Scope & Variables", "Project Deliverables · Configuration · Limitations")
logo(s); slide_num(s, 6, TOTAL)

# In Scope
rect(s, 0.3, 1.18, 8.1, 3.25, fill=DARK)
rect(s, 0.3, 1.18, 8.1, 0.4, fill=GREEN)
txt(s, "✅  In Scope (Deliverables)", 0.5, 1.21, 7.5, 0.36, sz=13, bold=True, color=WHITE, font="Calibri")
in_scope = [
    "Face recognition-based attendance (IN / OUT toggle per day)",
    "Multi-layer liveness detection (eye blink + 5-finger gesture)",
    "Admin Panel: registration, records, leaves, movements, reports, notices",
    "Employee Panel: attendance, leave application, movement request, analytics",
    "Daily automated absent marking after Exit Time via background thread",
    "Email notifications (Present / Absent / OTP password reset)",
    "Cloud sync to remote MySQL database via configurable REST endpoint",
    "Windows desktop installer (NSIS .exe, ~452 MB, portable also available)",
]
for i, item in enumerate(in_scope):
    txt(s, "•  " + item, 0.5, 1.68+i*0.36, 7.7, 0.33, sz=11.5, color=WHITE, font="Calibri")

# Out of Scope
rect(s, 8.65, 1.18, 4.35, 1.7, fill=DARK)
rect(s, 8.65, 1.18, 4.35, 0.4, fill=PINK)
txt(s, "❌  Out of Scope", 8.82, 1.21, 4.0, 0.36, sz=13, bold=True, color=WHITE, font="Calibri")
out_scope = ["Multi-camera simultaneous use", "Mobile app (future plan)",
             "macOS / Linux installer", "Role-based admin tiers", "Payroll integration"]
for i, item in enumerate(out_scope):
    txt(s, "✗  " + item, 8.82, 1.68+i*0.28, 4.1, 0.25, sz=11, color=RGBColor(0xFF,0xAA,0xCC), font="Calibri")

# Key variables / config
rect(s, 8.65, 3.02, 4.35, 2.42, fill=DARK)
rect(s, 8.65, 3.02, 4.35, 0.4, fill=YELLOW)
txt(s, "⚙  Key Config Variables", 8.82, 3.05, 4.0, 0.36, sz=13, bold=True,
    color=RGBColor(0,0,0), font="Calibri")
config_vars = [
    ("EAR_THRESHOLD",    "0.24 (blink sensitivity)"),
    ("BLINK_FRAMES",     "2 (min consecutive frames)"),
    ("Face Tolerance",   "0.5 (recognition strictness)"),
    ("Sync Interval",    "15 minutes (background)"),
    ("Session Timeout",  "30 min (employee token)"),
    ("OTP Expiry",       "5 minutes (password reset)"),
]
for i, (var, val) in enumerate(config_vars):
    rect(s, 8.68, 3.5+i*0.32, 4.28, 0.29, fill=RGBColor(0x10,0x10,0x30) if i%2==0 else DARK)
    txt(s, var, 8.8, 3.52+i*0.32, 2.2, 0.25, sz=10.5, bold=True, color=YELLOW, font="Calibri")
    txt(s, val, 11.0, 3.52+i*0.32, 1.85, 0.25, sz=10.5, color=LGRAY, font="Calibri")

# Deliverables
rect(s, 0.3, 4.52, 8.1, 1.92, fill=DARK)
rect(s, 0.3, 4.52, 8.1, 0.4, fill=ACCENT)
txt(s, "📦  Final Deliverables", 0.5, 4.55, 7.5, 0.36, sz=13, bold=True, color=WHITE, font="Calibri")
deliverables = [
    ("Smart Attend Setup 0.0.0.exe",   "~452 MB NSIS Windows installer"),
    ("Smart Attend 0.0.0.exe",         "~452 MB portable (no install needed)"),
    ("smart_attendance.db",            "Auto-created SQLite local database"),
    ("Smart_Attendance_Documentation.docx", "Full technical documentation (Word)"),
]
for i, (name, desc) in enumerate(deliverables):
    rect(s, 0.35, 5.0+i*0.36, 7.98, 0.32, fill=RGBColor(0x10,0x10,0x38) if i%2==0 else DARK)
    txt(s, name, 0.5, 5.03+i*0.36, 3.8, 0.27, sz=11, bold=True, color=ACCENT2, font="Calibri")
    txt(s, desc, 4.3, 5.03+i*0.36, 3.9, 0.27, sz=11, color=LGRAY, font="Calibri")

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 7 — OUTPUT: SCREENSHOTS (Part 1)
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
add_bg(s, BG_IMG)
header_bar(s, "Project Output — Screenshots (1/2)",
           "Admin Portal: Settings · Employee Registration")
logo(s); slide_num(s, 7, TOTAL)

# Screenshot 1 — Admin Settings
rect(s, 0.3, 1.18, 6.35, 4.05, fill=DARK, line=ACCENT, lw=0.8)
rect(s, 0.3, 1.18, 6.35, 0.38, fill=ACCENT)
txt(s, "Admin Portal — Settings Page", 0.5, 1.21, 5.9, 0.32, sz=12, bold=True, color=WHITE, font="Calibri")
if os.path.exists(SCREENSHOTS["Admin Settings"]):
    s.shapes.add_picture(SCREENSHOTS["Admin Settings"],
                         Inches(0.35), Inches(1.6), Inches(6.2), Inches(3.52))
rect(s, 0.3, 5.27, 6.35, 0.7, fill=DARK)
multiline(s, ["• Configure Entry/Exit time for attendance control",
              "• Toggle automated email notifications (Present & Absent)"],
          0.5, 5.3, 6.1, 0.65, sz=11, color=LGRAY, font="Calibri")

# Screenshot 2 — Register Employee
rect(s, 6.95, 1.18, 6.08, 4.05, fill=DARK, line=ACCENT2, lw=0.8)
rect(s, 6.95, 1.18, 6.08, 0.38, fill=ACCENT2)
txt(s, "Admin Portal — Register Employee", 7.1, 1.21, 5.7, 0.32, sz=12, bold=True, color=WHITE, font="Calibri")
if os.path.exists(SCREENSHOTS["Register Employee"]):
    s.shapes.add_picture(SCREENSHOTS["Register Employee"],
                         Inches(7.0), Inches(1.6), Inches(5.95), Inches(3.52))
rect(s, 6.95, 5.27, 6.08, 0.7, fill=DARK)
multiline(s, ["• Register with webcam capture or photo upload",
              "• Face validated before saving to database"],
          7.1, 5.3, 5.85, 0.65, sz=11, color=LGRAY, font="Calibri")

# Caption
rect(s, 0.3, 6.05, 12.73, 0.5, fill=RGBColor(0x05,0x05,0x18))
txt(s, "Smart Attend — Admin Portal screenshots showing real application screens running on Windows",
    0.5, 6.1, 12.33, 0.4, sz=10.5, italic=True, color=LGRAY, align=PP_ALIGN.CENTER, font="Calibri")

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 8 — OUTPUT: SCREENSHOTS (Part 2)
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
add_bg(s, BG_IMG)
header_bar(s, "Project Output — Screenshots (2/2)",
           "Attendance Scanner · Office Movement · System Overview")
logo(s); slide_num(s, 8, TOTAL)

# Left large: Attendance Scanner
rect(s, 0.3, 1.18, 6.05, 4.6, fill=DARK, line=YELLOW, lw=0.8)
rect(s, 0.3, 1.18, 6.05, 0.38, fill=YELLOW)
txt(s, "Liveness Attendance Scanner", 0.5, 1.21, 5.6, 0.32, sz=12, bold=True,
    color=RGBColor(0,0,0), font="Calibri")
if os.path.exists(SCREENSHOTS["Attendance Scanner"]):
    s.shapes.add_picture(SCREENSHOTS["Attendance Scanner"],
                         Inches(0.35), Inches(1.6), Inches(5.9), Inches(3.95))

# Top-right: Office Movement
rect(s, 6.65, 1.18, 6.35, 2.7, fill=DARK, line=GREEN, lw=0.8)
rect(s, 6.65, 1.18, 6.35, 0.38, fill=GREEN)
txt(s, "Office Movement Management", 6.82, 1.21, 6.0, 0.32, sz=12, bold=True, color=WHITE, font="Calibri")
if os.path.exists(SCREENSHOTS["Office Movement"]):
    s.shapes.add_picture(SCREENSHOTS["Office Movement"],
                         Inches(6.7), Inches(1.6), Inches(6.2), Inches(2.15))

# Bottom-right: Security
rect(s, 6.65, 4.02, 6.35, 1.76, fill=DARK, line=PINK, lw=0.8)
rect(s, 6.65, 4.02, 6.35, 0.38, fill=PINK)
txt(s, "Devices & Security Panel", 6.82, 4.05, 6.0, 0.32, sz=12, bold=True, color=WHITE, font="Calibri")
if os.path.exists(SCREENSHOTS["Devices & Security"]):
    s.shapes.add_picture(SCREENSHOTS["Devices & Security"],
                         Inches(6.7), Inches(4.44), Inches(6.2), Inches(1.22))

# Description row
rect(s, 0.3, 5.87, 12.73, 0.68, fill=RGBColor(0x05,0x05,0x18))
txt(s, "Scanner shows: Live webcam  ·  Face detection overlay  ·  Blink counter  ·  Finger count  ·  Match confidence %",
    0.5, 5.9, 12.3, 0.32, sz=11, color=WHITE, align=PP_ALIGN.CENTER, font="Calibri")
txt(s, "Office movement allows employees to log temporary exits with admin approval and automatic return tracking",
    0.5, 6.22, 12.3, 0.28, sz=10.5, italic=True, color=LGRAY, align=PP_ALIGN.CENTER, font="Calibri")

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 9 — CONCLUSION
# ══════════════════════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
add_bg(s, BG_IMG)
header_bar(s, "Conclusion", "Achievements · Limitations · Future Work")
logo(s); slide_num(s, 9, TOTAL)

# Left: Achievements
rect(s, 0.3, 1.18, 6.0, 4.8, fill=DARK)
rect(s, 0.3, 1.18, 6.0, 0.4, fill=GREEN)
txt(s, "✅  Achievements", 0.5, 1.21, 5.5, 0.36, sz=13, bold=True, color=WHITE, font="Calibri")
achievements = [
    "Fully automated attendance via 128-D face recognition",
    "Anti-spoofing via eye blink + 5-finger liveness detection",
    "Complete Admin + Employee dashboards built and deployed",
    "Automated absent marking & email notification system",
    "MySQL / SQLite dual-DB with automatic fallback support",
    "Windows installer (NSIS .exe) built and tested successfully",
    "Cloud sync engine with background daemon thread",
    "OTP-based password reset + account lockout security",
    "AI analytics: attendance, punctuality, productivity scores",
]
for i, ach in enumerate(achievements):
    rect(s, 0.35, 1.66+i*0.36, 5.9, 0.32, fill=RGBColor(0x05,0x20,0x10) if i%2==0 else DARK)
    txt(s, "✓  " + ach, 0.5, 1.69+i*0.36, 5.7, 0.28, sz=11.5, color=RGBColor(0xAA,0xFF,0xCC), font="Calibri")

# Right: Limitations + Future
rect(s, 6.6, 1.18, 6.4, 2.4, fill=DARK)
rect(s, 6.6, 1.18, 6.4, 0.4, fill=PINK)
txt(s, "⚠  Current Limitations", 6.78, 1.21, 6.0, 0.36, sz=13, bold=True, color=WHITE, font="Calibri")
limits = ["Single webcam only (no multi-gate support)",
          "Masked faces not recognized by current model",
          "Windows only (macOS/Linux build pending)",
          "Large installer size (~452 MB)"]
for i, lim in enumerate(limits):
    txt(s, "•  " + lim, 6.78, 1.66+i*0.42, 6.1, 0.38, sz=11.5, color=RGBColor(0xFF,0xAA,0xCC), font="Calibri")

rect(s, 6.6, 3.72, 6.4, 2.28, fill=DARK)
rect(s, 6.6, 3.72, 6.4, 0.4, fill=YELLOW)
txt(s, "🚀  Future Enhancements", 6.78, 3.75, 6.0, 0.36, sz=13, bold=True,
    color=RGBColor(0,0,0), font="Calibri")
futures = ["Multi-camera + multi-gate support",
           "ArcFace deep learning model upgrade",
           "Mobile companion app (React Native)",
           "Mask detection + voice biometrics fallback",
           "Real-time WebSocket dashboard updates"]
for i, fut in enumerate(futures):
    txt(s, "▸  " + fut, 6.78, 4.2+i*0.36, 6.1, 0.32, sz=11.5, color=YELLOW, font="Calibri")

# Thank You footer
rect(s, 0.3, 6.1, 12.73, 1.0, fill=SBLUE)
txt(s, "Thank You!", 1.0, 6.2, 11.33, 0.5, sz=26, bold=True,
    color=WHITE, align=PP_ALIGN.CENTER, font="Calibri")
txt(s, "Manas Kumar Rana  ·  OCAC  ·  Guide: Sambit Subhasish Sahu  ·  June 2026",
    1.0, 6.68, 11.33, 0.35, sz=11, italic=True, color=LGRAY,
    align=PP_ALIGN.CENTER, font="Calibri")

# ── Save ──────────────────────────────────────────────────────────────────────
prs.save(OUT_PATH)
print(f"[SUCCESS] PPT saved to:\n  {OUT_PATH}")
print(f"  Slides: 9  |  Size: {os.path.getsize(OUT_PATH):,} bytes")
