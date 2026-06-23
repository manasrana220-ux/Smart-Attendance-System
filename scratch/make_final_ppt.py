"""
Smart Attendance System - 10-Slide Final Project Presentation
Exact format as requested by the user.
"""

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.oxml.ns import qn
from lxml import etree
import os

OUT  = r"c:\Users\ASUS\OneDrive\Desktop\Smart_Attedance\Smart_Attendance_Final_PPT.pptx"
BG   = r"C:\Users\ASUS\.gemini\antigravity-ide\brain\2d9e34e0-9bca-4c09-a1b6-6c478f6db5f7\ppt_background_1782150216015.png"
ICON = r"c:\Users\ASUS\OneDrive\Desktop\Smart_Attedance\frontend\public\favicon.png"
SS   = r"C:\Users\ASUS\.gemini\antigravity-ide\brain\2d9e34e0-9bca-4c09-a1b6-6c478f6db5f7"

SHOTS = {
    "settings":   os.path.join(SS, "media__1780822042170.png"),
    "register":   os.path.join(SS, "media__1780822071479.png"),
    "movement":   os.path.join(SS, "media__1781845397541.png"),
    "scanner":    os.path.join(SS, "media__1782058083743.png"),
    "security":   os.path.join(SS, "media__1782045224333.png"),
}

# ── palette ────────────────────────────────────────────────────────────────────
NAVY   = RGBColor(0x0D,0x0D,0x2B)
DARK   = RGBColor(0x10,0x10,0x30)
CARD   = RGBColor(0x16,0x16,0x3A)
BLU    = RGBColor(0x00,0x78,0xD4)
LBLU   = RGBColor(0x00,0xBC,0xF2)
WHITE  = RGBColor(0xFF,0xFF,0xFF)
LGRAY  = RGBColor(0xCC,0xD6,0xE8)
GRN    = RGBColor(0x0A,0xC2,0x58)
YEL    = RGBColor(0xFF,0xC0,0x00)
PNK    = RGBColor(0xE0,0x40,0x8A)
ORG    = RGBColor(0xFF,0x7A,0x00)
DBL    = RGBColor(0x00,0x3A,0x6B)
RED    = RGBColor(0xD0,0x20,0x20)

prs = Presentation()
prs.slide_width  = Inches(13.33)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]

# ═══════════════════════════════════════════════════════
# CORE HELPERS
# ═══════════════════════════════════════════════════════

def bg(slide):
    p = slide.shapes.add_picture(BG, Inches(0), Inches(0), Inches(13.33), Inches(7.5))
    slide.shapes._spTree.remove(p._element)
    slide.shapes._spTree.insert(2, p._element)

def R(slide, l, t, w, h, fill=None, line=None, lw=1.0):
    s = slide.shapes.add_shape(1, Inches(l), Inches(t), Inches(w), Inches(h))
    if fill: s.fill.solid(); s.fill.fore_color.rgb = fill
    else:     s.fill.background()
    if line:  s.line.color.rgb = line; s.line.width = Pt(lw)
    else:      s.line.fill.background()
    return s

def T(slide, text, l, t, w, h, sz=13, bold=False, italic=False,
      color=WHITE, align=PP_ALIGN.LEFT, font="Calibri", wrap=True):
    tb = slide.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    tb.word_wrap = wrap
    tf = tb.text_frame; tf.word_wrap = wrap
    p  = tf.paragraphs[0]; p.alignment = align
    r  = p.add_run()
    r.text = text; r.font.size = Pt(sz); r.font.bold = bold
    r.font.italic = italic; r.font.color.rgb = color; r.font.name = font
    return tb

def ML(slide, lines, l, t, w, h, sz=12, bold=False, color=WHITE,
       align=PP_ALIGN.LEFT, font="Calibri", bullet_color=None):
    tb = slide.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    tb.word_wrap = True; tf = tb.text_frame; tf.word_wrap = True
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        r = p.add_run(); r.text = line; r.font.size = Pt(sz)
        r.font.bold  = bold
        r.font.color.rgb = color; r.font.name = font
    return tb

def logo(slide):
    if os.path.exists(ICON):
        slide.shapes.add_picture(ICON, Inches(12.55), Inches(0.1), Inches(0.68), Inches(0.68))

def snum(slide, n):
    T(slide, f"{n} / 10", 12.4, 7.2, 0.8, 0.25, sz=9, color=LGRAY, align=PP_ALIGN.RIGHT)

def hdr(slide, title, sub=""):
    R(slide, 0, 0, 13.33, 1.08, fill=RGBColor(0x05,0x05,0x1C))
    R(slide, 0, 0, 0.07,  1.08, fill=BLU)
    T(slide, title, 0.22, 0.08, 11, 0.52, sz=26, bold=True, color=WHITE, font="Calibri")
    if sub:
        T(slide, sub, 0.22, 0.64, 11, 0.38, sz=12, italic=True, color=LBLU, font="Calibri")

def arrow_box(slide, label, l, t, w=2.0, h=0.52, fill=BLU, tc=WHITE, sz=12):
    R(slide, l, t, w, h, fill=fill)
    T(slide, label, l, t+0.05, w, h-0.05, sz=sz, bold=True, color=tc,
      align=PP_ALIGN.CENTER, font="Calibri")

def down_arrow(slide, l, t, color=LBLU):
    T(slide, "▼", l, t, 0.5, 0.35, sz=14, bold=True, color=color, align=PP_ALIGN.CENTER, font="Wingdings 3")

def pill(slide, text, l, t, w=1.6, h=0.38, fill=BLU, tc=WHITE, sz=11):
    R(slide, l, t, w, h, fill=fill)
    T(slide, text, l, t+0.04, w, h-0.04, sz=sz, bold=True, color=tc,
      align=PP_ALIGN.CENTER, font="Calibri")

# ═══════════════════════════════════════════════════════
# SLIDE 1 — TITLE
# ═══════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
bg(s)
R(s, 0, 0,     13.33, 0.07, fill=BLU)
R(s, 0, 7.43,  13.33, 0.07, fill=BLU)
R(s, 0, 7.15,  13.33, 0.35, fill=DBL)

# Central title card
R(s, 1.5, 0.55, 10.33, 6.3, fill=RGBColor(0x06,0x06,0x1C))
R(s, 1.5, 0.55, 10.33, 0.06, fill=BLU)
R(s, 1.5, 6.79, 10.33, 0.06, fill=BLU)

# Project icon
if os.path.exists(ICON):
    s.shapes.add_picture(ICON, Inches(6.12), Inches(0.8), Inches(1.1), Inches(1.1))

T(s, "SMART ATTENDANCE SYSTEM", 1.7, 2.0, 9.93, 1.05,
  sz=40, bold=True, color=WHITE, align=PP_ALIGN.CENTER, font="Calibri")

T(s, "AI-Powered Face Recognition Attendance Management",
  1.7, 3.1, 9.93, 0.6, sz=16, italic=True, color=LBLU,
  align=PP_ALIGN.CENTER, font="Calibri")

R(s, 3.5, 3.82, 6.33, 0.05, fill=BLU)

# Info rows
rows = [
    ("Presented By", "Manas Kumar Rana"),
    ("Guide",        "Sambit Subhasish Sahu"),
    ("Institution",  "OCAC (Odisha Computer Application Centre)"),
    ("Year",         "2026"),
]
for i,(lbl,val) in enumerate(rows):
    R(s, 2.0, 4.05+i*0.55, 9.33, 0.48,
      fill=RGBColor(0x0A,0x0A,0x28) if i%2==0 else RGBColor(0x06,0x06,0x1C))
    T(s, lbl, 2.15, 4.08+i*0.55, 2.5, 0.4, sz=12, bold=True, color=LBLU, font="Calibri")
    T(s, val, 4.65, 4.08+i*0.55, 6.4, 0.4, sz=12,             color=WHITE, font="Calibri")

# Tech pills
techs = [("Python",BLU),("Flask",GRN),("React.js",LBLU),("MediaPipe",YEL),("Electron",PNK)]
for i,(t_,c) in enumerate(techs):
    pill(s, t_, 1.85+i*2.0, 6.5, 1.7, 0.36, fill=c,
         tc=RGBColor(0,0,0) if c==YEL else WHITE, sz=11)

# ═══════════════════════════════════════════════════════
# SLIDE 2 — PROJECT OVERVIEW
# ═══════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
bg(s); hdr(s, "Project Overview", "Problem · Solution · Benefits · Flow")
logo(s); snum(s, 2)

# ── Problem column ──
R(s, 0.3, 1.18, 3.7, 5.85, fill=CARD)
R(s, 0.3, 1.18, 3.7, 0.42, fill=RED)
T(s, "⚠  PROBLEM", 0.48, 1.22, 3.3, 0.36, sz=13, bold=True, color=WHITE, font="Calibri")
probs = ["Manual paper registers","Proxy / buddy attendance",
         "Time-consuming process","No real-time monitoring",
         "No automated reports","Easy to manipulate data"]
for i,p in enumerate(probs):
    R(s, 0.35,1.68+i*0.72, 3.58,0.65, fill=RGBColor(0x28,0x06,0x06) if i%2==0 else CARD)
    T(s, "✗  "+p, 0.5,1.74+i*0.72, 3.3,0.55, sz=12, color=RGBColor(0xFF,0xBB,0xBB), font="Calibri")

# ── Solution column ──
R(s, 4.25, 1.18, 4.85, 5.85, fill=CARD)
R(s, 4.25, 1.18, 4.85, 0.42, fill=BLU)
T(s, "✅  SOLUTION", 4.42, 1.22, 4.5, 0.36, sz=13, bold=True, color=WHITE, font="Calibri")
sols = ["Face Recognition (128-D)","Eye Blink Verification (EAR)",
        "5-Finger Gesture Check","AI Attendance Analytics",
        "Cloud Sync + Email Alerts","Automated Absent Marking"]
for i,p in enumerate(sols):
    R(s, 4.3,1.68+i*0.72, 4.73,0.65, fill=RGBColor(0x04,0x14,0x28) if i%2==0 else CARD)
    T(s, "✓  "+p, 4.45,1.74+i*0.72, 4.5,0.55, sz=12, color=RGBColor(0xAA,0xDD,0xFF), font="Calibri")

# ── Benefits column ──
R(s, 9.35, 1.18, 3.65, 5.85, fill=CARD)
R(s, 9.35, 1.18, 3.65, 0.42, fill=GRN)
T(s, "🚀  BENEFITS", 9.5, 1.22, 3.3, 0.36, sz=13, bold=True, color=WHITE, font="Calibri")
bens = [("⚡","Fast & Efficient"),("🔒","Highly Secure"),("🤖","Fully Automated"),
        ("🎯","Highly Accurate"),("💰","No Extra Hardware"),("📊","Smart Analytics")]
for i,(ic,b) in enumerate(bens):
    R(s, 9.4,1.68+i*0.72, 3.53,0.65, fill=RGBColor(0x04,0x1E,0x0E) if i%2==0 else CARD)
    T(s, ic+"  "+b, 9.55,1.74+i*0.72, 3.3,0.55, sz=12, color=RGBColor(0xAA,0xFF,0xCC), font="Calibri")

# ── Flow diagram at bottom ──
R(s, 0.3, 7.12, 12.73, 0.33, fill=DBL)
flow = [("Employee",BLU),("→ Camera",DARK),("→ AI Engine",PNK),
        ("→ Verification",YEL),("→ Database",GRN),("→ Report",LBLU)]
for i,(lbl,col) in enumerate(flow):
    T(s, lbl, 0.5+i*2.15, 7.14, 2.0, 0.28, sz=11, bold=True,
      color=YEL if col==YEL else col, align=PP_ALIGN.CENTER, font="Calibri")

# ═══════════════════════════════════════════════════════
# SLIDE 3 — SYSTEM ARCHITECTURE
# ═══════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
bg(s); hdr(s, "System Architecture", "Component Diagram · Technology Stack")
logo(s); snum(s, 3)

# LEFT: architecture diagram
R(s, 0.3, 1.18, 7.2, 6.1, fill=DARK, line=BLU, lw=1.0)
T(s, "SYSTEM ARCHITECTURE DIAGRAM", 0.5, 1.22, 6.7, 0.35,
  sz=11, bold=True, color=BLU, align=PP_ALIGN.CENTER, font="Calibri")

# boxes + arrows
boxes = [
    (2.6, 1.7,  3.2, 0.52, "Employee Webcam",       BLU,  WHITE),
    (2.6, 2.5,  3.2, 0.52, "React.js Frontend",     LBLU, DARK),
    (2.6, 3.3,  3.2, 0.52, "Flask REST API",         GRN,  WHITE),
    (0.7, 4.22, 2.5, 0.52, "AI Engine (MediaPipe)",  PNK,  WHITE),
    (4.1, 4.22, 2.5, 0.52, "Database (SQLite/MySQL)",YEL,  DARK),
    (0.7, 5.1,  2.5, 0.52, "Admin Dashboard",        BLU,  WHITE),
    (4.1, 5.1,  2.5, 0.52, "Employee Portal",         GRN,  WHITE),
]
for (bx,by,bw,bh,label,fill,tc) in boxes:
    R(s, bx, by, bw, bh, fill=fill)
    T(s, label, bx, by+0.07, bw, bh-0.07, sz=11.5, bold=True,
      color=tc, align=PP_ALIGN.CENTER, font="Calibri")

# vertical arrows
for ay in [2.24, 3.04, 3.84]:
    T(s, "↓", 4.1, ay, 0.5, 0.28, sz=14, bold=True, color=LBLU,
      align=PP_ALIGN.CENTER, font="Calibri")
# branch arrows
T(s, "↙", 2.5, 4.05, 0.5, 0.25, sz=13, bold=True, color=LBLU, align=PP_ALIGN.CENTER, font="Calibri")
T(s, "↘", 4.5, 4.05, 0.5, 0.25, sz=13, bold=True, color=LBLU, align=PP_ALIGN.CENTER, font="Calibri")
T(s, "↓", 1.85, 4.76, 0.5, 0.28, sz=14, bold=True, color=LBLU, align=PP_ALIGN.CENTER, font="Calibri")
T(s, "↓", 5.3,  4.76, 0.5, 0.28, sz=14, bold=True, color=LBLU, align=PP_ALIGN.CENTER, font="Calibri")

# RIGHT: Technologies
R(s, 7.75, 1.18, 5.28, 6.1, fill=DARK, line=LBLU, lw=1.0)
T(s, "TECHNOLOGIES USED", 7.95, 1.22, 4.8, 0.35,
  sz=11, bold=True, color=LBLU, align=PP_ALIGN.CENTER, font="Calibri")

techs = [
    ("🖥 Electron",     "Desktop shell — wraps the entire app as a Windows .exe installer"),
    ("⚛ React.js",     "Frontend UI framework (Vite 8 bundler, Vanilla CSS glassmorphism)"),
    ("🐍 Flask",        "Python REST API backend — handles all business logic on port 5000"),
    ("💾 SQLite",       "Local offline database auto-created in %APPDATA%\\SmartAttendance"),
    ("☁ MySQL",        "Optional cloud/LAN database for multi-branch data synchronisation"),
    ("🤖 face_recog.",  "dlib 128-D face embeddings for employee identification (tolerance 0.5)"),
    ("👁 MediaPipe",   "FaceMesh (468 pts) for EAR blink detection; Hands (21 pts) for gesture"),
    ("📧 smtplib",     "Built-in SMTP email — sends Present/Absent/OTP emails automatically"),
]
for i,(name,desc) in enumerate(techs):
    bg_ = RGBColor(0x0A,0x0A,0x28) if i%2==0 else DARK
    R(s, 7.8, 1.65+i*0.57, 5.18, 0.52, fill=bg_)
    T(s, name, 7.92, 1.68+i*0.57, 1.6, 0.44, sz=11, bold=True, color=LBLU, font="Calibri")
    T(s, desc, 9.52, 1.68+i*0.57, 3.36, 0.44, sz=9.5, color=LGRAY, font="Calibri", wrap=True)

# ═══════════════════════════════════════════════════════
# SLIDE 4 — AI MODELS & FACE RECOGNITION
# ═══════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
bg(s); hdr(s, "AI Models & Computer Vision", "Face Recognition Engine · dlib · HOG Detector")
logo(s); snum(s, 4)

# Left: Face recognition explanation
R(s, 0.3, 1.18, 6.1, 6.1, fill=DARK, line=BLU, lw=1.0)
T(s, "FACE RECOGNITION MODEL", 0.5, 1.22, 5.7, 0.38,
  sz=13, bold=True, color=BLU, align=PP_ALIGN.CENTER, font="Calibri")

# Model info cards
info = [
    (BLU,  "Library Used",     "face_recognition (built on dlib C++ library)"),
    (LBLU, "Face Detector",    "HOG (Histogram of Oriented Gradients) detector"),
    (GRN,  "Encoding Network", "ResNet-34 based 128-dimensional face embedding"),
    (YEL,  "Comparison Method","Euclidean distance between stored & live encodings"),
    (PNK,  "Tolerance Setting","0.5 — higher = strict, lower = lenient matching"),
    (ORG,  "Confidence Score", "Distance 0.0→100%  |  Distance 0.5→80% (live HUD)"),
    (LBLU, "Frame Optimization","Frames resized to 50% before recognition for speed"),
]
for i,(col,k,v) in enumerate(info):
    R(s, 0.35, 1.68+i*0.72, 5.98, 0.65, fill=RGBColor(0x06,0x06,0x22) if i%2==0 else DARK)
    R(s, 0.35, 1.68+i*0.72, 0.05, 0.65, fill=col)
    T(s, k, 0.5,  1.73+i*0.72, 1.9, 0.55, sz=11, bold=True, color=col, font="Calibri")
    T(s, v, 2.4,  1.73+i*0.72, 3.8, 0.55, sz=11,             color=WHITE, font="Calibri", wrap=True)

# Right: Step-by-step diagram
R(s, 6.65, 1.18, 6.35, 6.1, fill=DARK, line=LBLU, lw=1.0)
T(s, "HOW FACE RECOGNITION WORKS", 6.85, 1.22, 5.95, 0.38,
  sz=13, bold=True, color=LBLU, align=PP_ALIGN.CENTER, font="Calibri")

steps = [
    (BLU,  "STEP 1",  "Capture Frame",         "Webcam captures live video frame in real time"),
    (LBLU, "STEP 2",  "Face Detection",         "HOG detector locates all face regions in frame"),
    (GRN,  "STEP 3",  "Extract Encoding",       "ResNet-34 generates 128-number face descriptor"),
    (YEL,  "STEP 4",  "Database Matching",      "Compare with all stored employee encodings"),
    (PNK,  "STEP 5",  "Calculate Confidence",   "Euclidean distance → confidence percentage"),
    (ORG,  "STEP 6",  "Identify Employee",      "Best match below tolerance = employee identified"),
]
for i,(col,num,step,desc) in enumerate(steps):
    ly = 1.72+i*0.83
    R(s, 6.75, ly, 0.9, 0.68, fill=col)
    T(s, num, 6.75, ly+0.14, 0.9, 0.38,
      sz=9, bold=True, color=RGBColor(0,0,0) if col==YEL else WHITE,
      align=PP_ALIGN.CENTER, font="Calibri")
    R(s, 7.65, ly, 5.25, 0.68, fill=RGBColor(0x08,0x08,0x26) if i%2==0 else DARK)
    T(s, step, 7.78, ly+0.03, 2.2, 0.3, sz=11.5, bold=True, color=col, font="Calibri")
    T(s, desc, 7.78, ly+0.32, 5.0, 0.32, sz=10.5, color=LGRAY, font="Calibri", wrap=True)
    if i < 5:
        T(s, "▼", 7.12, ly+0.7, 0.5, 0.22, sz=11, bold=True, color=LBLU,
          align=PP_ALIGN.CENTER, font="Calibri")

# ═══════════════════════════════════════════════════════
# SLIDE 5 — LIVENESS DETECTION
# ═══════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
bg(s); hdr(s, "Liveness Detection", "Anti-Spoofing: Eye Blink (EAR) + Hand Gesture Verification")
logo(s); snum(s, 5)

# Top banner: why needed
R(s, 0.3, 1.18, 12.73, 0.72, fill=RGBColor(0x28,0x06,0x28))
R(s, 0.3, 1.18, 0.06,  0.72, fill=PNK)
T(s, "⚠  WHY LIVENESS DETECTION?  →  Prevents fake attendance using a printed photo or screen of an employee!",
  0.45, 1.32, 12.4, 0.45, sz=12.5, bold=True, color=RGBColor(0xFF,0xCC,0xFF), font="Calibri")

# ── Eye Blink Detection ──
R(s, 0.3, 2.0, 6.2, 4.85, fill=DARK, line=GRN, lw=1.0)
R(s, 0.3, 2.0, 6.2, 0.42, fill=GRN)
T(s, "👁  EYE BLINK DETECTION", 0.48, 2.03, 5.8, 0.36, sz=13, bold=True, color=WHITE, font="Calibri")

blink_info = [
    ("Model",      "MediaPipe FaceMesh"),
    ("Landmarks",  "468 facial landmark points"),
    ("Technique",  "EAR — Eye Aspect Ratio"),
    ("Formula",    "EAR = (‖p2−p6‖+‖p3−p5‖) / (2×‖p1−p4‖)"),
    ("Threshold",  "EAR < 0.24 → Eye is Closed"),
    ("Min Blinks", "At least 1 complete blink required"),
    ("Frames",     "Min 2 consecutive closed-eye frames"),
]
for i,(k,v) in enumerate(blink_info):
    R(s, 0.35, 2.48+i*0.34, 6.08, 0.32, fill=RGBColor(0x04,0x1C,0x08) if i%2==0 else DARK)
    T(s, k,  0.5,  2.51+i*0.34, 1.55, 0.28, sz=11, bold=True, color=GRN, font="Calibri")
    T(s, v,  2.05, 2.51+i*0.34, 4.3,  0.28, sz=11,             color=WHITE, font="Calibri")

# Blink flow
R(s, 0.3, 4.87, 6.2, 1.5, fill=RGBColor(0x04,0x14,0x06))
T(s, "BLINK FLOW:", 0.5, 4.93, 2.5, 0.3, sz=10, bold=True, color=GRN, font="Calibri")
bflow = ["Face Detected", "EAR Monitored", "EAR < 0.24", "Blink Counted", "Min 1 Blink ✓"]
for i,bf in enumerate(bflow):
    pill(s, bf, 0.38+i*1.22, 5.28, 1.14, 0.38,
         fill=GRN if i==4 else RGBColor(0x08,0x38,0x12), tc=WHITE, sz=9.5)
    if i<4:
        T(s, "→", 1.42+i*1.22, 5.3, 0.2, 0.3, sz=11, bold=True, color=GRN,
          align=PP_ALIGN.CENTER, font="Calibri")

# ── Hand Gesture ──
R(s, 6.75, 2.0, 6.28, 4.85, fill=DARK, line=YEL, lw=1.0)
R(s, 6.75, 2.0, 6.28, 0.42, fill=YEL)
T(s, "✋  HAND GESTURE VERIFICATION", 6.92, 2.03, 5.9, 0.36, sz=13, bold=True,
  color=DARK, font="Calibri")

gest_info = [
    ("Model",      "MediaPipe Hands"),
    ("Landmarks",  "21 hand keypoint coordinates"),
    ("Tip IDs",    "[4, 8, 12, 16, 20] — finger tips"),
    ("Thumb Check","Compares tip.x with knuckle.x (orientation-aware)"),
    ("4 Fingers",  "tip.y < pip.y → finger is extended (up)"),
    ("Required",   "All 5 fingers must be raised simultaneously"),
    ("Validation", "finger_count == 5 → gesture verified"),
]
for i,(k,v) in enumerate(gest_info):
    R(s, 6.8, 2.48+i*0.34, 6.16, 0.32, fill=RGBColor(0x20,0x18,0x00) if i%2==0 else DARK)
    T(s, k,  6.95, 2.51+i*0.34, 1.7,  0.28, sz=11, bold=True, color=YEL, font="Calibri")
    T(s, v,  8.65, 2.51+i*0.34, 4.2,  0.28, sz=11,             color=WHITE, font="Calibri", wrap=True)

R(s, 6.75, 4.87, 6.28, 1.5, fill=RGBColor(0x18,0x10,0x00))
T(s, "GESTURE FLOW:", 6.95, 4.93, 2.5, 0.3, sz=10, bold=True, color=YEL, font="Calibri")
gflow = ["5 Fingers", "All Tips UP", "Count = 5", "Verified ✓"]
for i,gf in enumerate(gflow):
    pill(s, gf, 6.83+i*1.5, 5.28, 1.38, 0.38,
         fill=YEL if i==3 else RGBColor(0x35,0x25,0x00),
         tc=DARK if i==3 else WHITE, sz=9.5)
    if i<3:
        T(s, "→", 8.13+i*1.5, 5.3, 0.2, 0.3, sz=11, bold=True, color=YEL,
          align=PP_ALIGN.CENTER, font="Calibri")

# ═══════════════════════════════════════════════════════
# SLIDE 6 — ATTENDANCE WORKFLOW / DFD
# ═══════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
bg(s); hdr(s, "Attendance Workflow (DFD)", "Step-by-Step Process · Decision Logic · Key Rules")
logo(s); snum(s, 6)

# Left: Main DFD flow
R(s, 0.3, 1.18, 6.5, 6.1, fill=DARK, line=BLU, lw=1.0)
T(s, "DATA FLOW DIAGRAM", 0.5, 1.22, 6.0, 0.35,
  sz=12, bold=True, color=BLU, align=PP_ALIGN.CENTER, font="Calibri")

dfd = [
    (BLU,  "1. Webcam Frame Captured",     None),
    (LBLU, "2. Face Detection",             "❌ No face → 'No Person Detected'"),
    (GRN,  "3. Office Hours Check",         "❌ After Exit Time → 'Office Closed'"),
    (PNK,  "4. Face Recognition",           "❌ Unknown → 'Unrecognized Employee'"),
    (YEL,  "5. Blink Verification",         "❌ No blink → 'Please Blink Eyes'"),
    (ORG,  "6. 5-Finger Gesture Check",     "❌ Wrong count → 'Show All 5 Fingers'"),
    (GRN,  "7. Record Attendance (IN/OUT)", None),
    (LBLU, "8. Save Photo + Trigger Sync",  None),
    (BLU,  "9. Send Email Notification",    None),
]
for i,(col,step,fail) in enumerate(dfd):
    ly = 1.65+i*0.56
    R(s, 0.4,  ly, 3.8, 0.48, fill=col if i==0 or i>=6 else RGBColor(0x08,0x10,0x28))
    R(s, 0.4,  ly, 0.05,0.48, fill=col)
    tc = DARK if col==YEL and (i==0 or i>=6) else WHITE
    T(s, step, 0.55, ly+0.07, 3.55, 0.35, sz=10.5, bold=i==0 or i>=6,
      color=tc if (i==0 or i>=6) else col, font="Calibri")
    if fail:
        R(s, 4.25, ly, 2.45, 0.48, fill=RGBColor(0x30,0x06,0x06))
        T(s, fail, 4.32, ly+0.07, 2.35, 0.35, sz=9.5, color=RED, font="Calibri")
    if i < 8:
        T(s, "▼", 2.2, ly+0.5, 0.5, 0.18, sz=10, bold=True, color=LBLU,
          align=PP_ALIGN.CENTER, font="Calibri")

# Right: Key logic + rules
R(s, 7.05, 1.18, 5.98, 6.1, fill=DARK, line=GRN, lw=1.0)
T(s, "KEY ATTENDANCE LOGIC", 7.25, 1.22, 5.5, 0.35,
  sz=12, bold=True, color=GRN, align=PP_ALIGN.CENTER, font="Calibri")

rules = [
    (GRN,  "Confidence ≥ 80%",
     "Face match accepted only when Euclidean distance converts to ≥ 80% confidence score"),
    (LBLU, "Blink Count ≥ 1",
     "At least one complete eye blink (open→close→open) must be detected during scan"),
    (YEL,  "Finger Count = 5",
     "Exactly 5 fingers must be fully extended simultaneously on either hand"),
    (PNK,  "IN / OUT Toggle",
     "First scan of day → IN. If already IN and scans again → OUT. Cycle continues per day"),
    (ORG,  "Office Hours Guard",
     "Attendance blocked after Exit Time (only when a real face is in front of camera)"),
    (BLU,  "Session Management",
     "Each scan has a UUID session tracking blinks across frames; purged after 5 min idle"),
    (GRN,  "Auto Absent Marking",
     "Background thread checks every 60s after Exit Time; inserts 'Absent' for no-shows"),
]
for i,(col,title,desc) in enumerate(rules):
    R(s, 7.1, 1.65+i*0.72, 5.88, 0.65, fill=RGBColor(0x06,0x06,0x20) if i%2==0 else DARK)
    R(s, 7.1, 1.65+i*0.72, 0.05, 0.65, fill=col)
    T(s, title, 7.22, 1.68+i*0.72, 2.2, 0.28, sz=11, bold=True, color=col, font="Calibri")
    T(s, desc,  7.22, 1.96+i*0.72, 5.65,0.32, sz=10, color=LGRAY, font="Calibri", wrap=True)

# ═══════════════════════════════════════════════════════
# SLIDE 7 — DATABASE DESIGN (ER DIAGRAM)
# ═══════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
bg(s); hdr(s, "Database Design", "ER Diagram · Table Schema · Dual Database Support")
logo(s); snum(s, 7)

# ── ER Diagram (left) ──
R(s, 0.3, 1.18, 7.0, 6.1, fill=DARK, line=BLU, lw=1.0)
T(s, "ENTITY-RELATIONSHIP DIAGRAM", 0.5, 1.22, 6.6, 0.35,
  sz=12, bold=True, color=BLU, align=PP_ALIGN.CENTER, font="Calibri")

# Central entity: Employees
R(s, 2.6, 2.0, 2.5, 0.6, fill=BLU)
T(s, "EMPLOYEES", 2.6, 2.12, 2.5, 0.38, sz=13, bold=True, color=WHITE,
  align=PP_ALIGN.CENTER, font="Calibri")

# Related tables arranged around employees
er_tables = [
    (0.45, 1.82, 1.9, 0.5, "ADMINS",         LBLU, "manages"),
    (0.45, 3.0,  1.9, 0.5, "ATTENDANCE",      GRN,  "records"),
    (0.45, 4.18, 1.9, 0.5, "LEAVES",          YEL,  "applies"),
    (0.45, 5.35, 1.9, 0.5, "MOVEMENTS",       ORG,  "requests"),
    (5.2,  1.82, 1.9, 0.5, "NOTICES",         PNK,  "receives"),
    (5.2,  3.0,  1.9, 0.5, "EMAIL_LOGS",      LBLU, "triggers"),
    (5.2,  4.18, 1.9, 0.5, "SYNC_METADATA",   GRN,  "syncs"),
    (5.2,  5.35, 1.9, 0.5, "ANALYTICS_CACHE", YEL,  "generates"),
]
for (ex,ey,ew,eh,lbl,col,rel) in er_tables:
    R(s, ex, ey, ew, eh, fill=col if col!=YEL else col)
    T(s, lbl, ex, ey+0.1, ew, eh-0.1, sz=10.5, bold=True,
      color=DARK if col==YEL else WHITE, align=PP_ALIGN.CENTER, font="Calibri")
    # relation label
    side = "right" if ex < 2.5 else "left"
    rx = ex+ew+0.05 if side=="right" else ex-1.0
    T(s, rel, rx, ey+0.12, 0.95, 0.26, sz=8.5, italic=True, color=LGRAY, font="Calibri")

# connecting lines (simple text arrows)
for ey in [2.07, 3.25, 4.43, 5.6]:
    T(s, "──────────", 2.38, ey, 0.8, 0.3, sz=10, color=LGRAY,
      align=PP_ALIGN.CENTER, font="Courier New")
for ey in [2.07, 3.25, 4.43, 5.6]:
    T(s, "──────────", 4.7, ey, 0.8, 0.3, sz=10, color=LGRAY,
      align=PP_ALIGN.CENTER, font="Courier New")

# ── Schema details (right) ──
R(s, 7.55, 1.18, 5.48, 6.1, fill=DARK, line=YEL, lw=1.0)
T(s, "KEY TABLE SCHEMAS", 7.75, 1.22, 5.0, 0.35,
  sz=12, bold=True, color=YEL, align=PP_ALIGN.CENTER, font="Calibri")

schemas = [
    ("ATTENDANCE", YEL, ["ID, Employee_ID, Name","Date, Time, Status","Captured_Image (path)"]),
    ("EMPLOYEES",  BLU, ["Employee_ID (PK)","Name, Dept, Email","Phone, Photo_Path"]),
    ("LEAVES",     GRN, ["Leave_ID, Employee_ID","Type, Start/End Date","Status, Admin_Remarks"]),
    ("SETTINGS",   LBLU,["Entry_Time, Exit_Time","Emails_Enabled (bool)"]),
]
cy = 1.65
for (tbl,col,fields) in schemas:
    R(s, 7.6, cy, 5.38, 0.32, fill=col)
    T(s, "▶  "+tbl, 7.72, cy+0.05, 5.0, 0.24, sz=11, bold=True,
      color=DARK if col==YEL else WHITE, font="Calibri")
    cy += 0.32
    for f in fields:
        R(s, 7.6, cy, 5.38, 0.3, fill=RGBColor(0x08,0x08,0x26))
        T(s, "    "+f, 7.72, cy+0.04, 5.2, 0.24, sz=10.5, color=LGRAY, font="Courier New")
        cy += 0.3
    cy += 0.12

# DB tech badges
R(s, 7.6, cy+0.1, 5.38, 0.72, fill=RGBColor(0x04,0x04,0x18))
T(s, "💾 SQLite (Local)", 7.75, cy+0.15, 2.5, 0.28, sz=11, bold=True, color=YEL, font="Calibri")
T(s, "Auto-created in %APPDATA%\\SmartAttendance\\", 7.75, cy+0.43, 5.1, 0.28, sz=9.5, color=LGRAY, font="Calibri")
T(s, "☁ MySQL (Cloud)",  10.3, cy+0.15, 2.5, 0.28, sz=11, bold=True, color=LBLU, font="Calibri")

# ═══════════════════════════════════════════════════════
# SLIDE 8 — FEATURES & MODULES
# ═══════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
bg(s); hdr(s, "Features & Modules", "Admin Panel · Employee Panel · Security")
logo(s); snum(s, 8)

modules = [
    ("ADMIN MODULE", BLU, [
        "Employee Registration (webcam / photo)",
        "Real-time Attendance Monitoring",
        "Leave Application Approval/Rejection",
        "Office Movement Management",
        "Attendance Reports (PDF & CSV)",
        "AI Analytics Dashboard",
        "Broadcast Notice Board",
        "Cloud Sync Dashboard",
        "Email Notification Logs",
        "Entry/Exit Time Configuration",
    ]),
    ("EMPLOYEE MODULE", GRN, [
        "Secure Login (bcrypt + lockout)",
        "Personal Attendance History",
        "Leave Application Submission",
        "Office Movement Requests",
        "AI Insights (Attendance Score)",
        "Punctuality & Productivity Score",
        "Notice Board (admin messages)",
        "Profile Update & Photo Change",
        "OTP-based Forgot Password",
        "Change Password (old required)",
    ]),
    ("SECURITY FEATURES", PNK, [
        "Admin: SHA-256 password hashing",
        "Employee: bcrypt + salt hashing",
        "Account lockout (5 failed attempts)",
        "UUID session tokens (30 min expiry)",
        "OTP reset via email (5 min expiry)",
        "Password strength validator",
        "Eye blink liveness check (EAR)",
        "5-finger gesture anti-spoofing",
        "Office-hours attendance guard",
        "Stale session auto-cleanup (5 min)",
    ]),
]
for ci,(title,col,items) in enumerate(modules):
    lx = 0.3 + ci * 4.37
    R(s, lx, 1.18, 4.18, 0.42, fill=col)
    T(s, title, lx+0.12, 1.21, 3.94, 0.36, sz=13, bold=True,
      color=DARK if col==YEL else WHITE, font="Calibri")
    R(s, lx, 1.6, 4.18, 5.65, fill=DARK)
    for i,item in enumerate(items):
        bg_ = RGBColor(0x08,0x08,0x28) if i%2==0 else DARK
        if ci==0: bg_ = RGBColor(0x04,0x0C,0x28) if i%2==0 else DARK
        if ci==1: bg_ = RGBColor(0x04,0x18,0x08) if i%2==0 else DARK
        if ci==2: bg_ = RGBColor(0x22,0x04,0x18) if i%2==0 else DARK
        R(s, lx+0.05, 1.65+i*0.52, 4.07, 0.48, fill=bg_)
        T(s, "•  "+item, lx+0.18, 1.69+i*0.52, 3.82, 0.4, sz=11.5, color=WHITE, font="Calibri")

# ═══════════════════════════════════════════════════════
# SLIDE 9 — PROJECT OUTPUT / SCREENSHOTS
# ═══════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
bg(s); hdr(s, "Project Output — Application Screenshots",
           "Real screens from the running Smart Attend desktop application")
logo(s); snum(s, 9)

# Top row: 2 large screenshots
shots_top = [
    ("settings", "Admin — Settings Page",
     BLU, "Configure Entry/Exit time · Toggle email notifications · View email logs"),
    ("register", "Admin — Register Employee",
     GRN, "Add employee with webcam/photo · Face validated before saving to DB"),
]
for i,(key,title,col,desc) in enumerate(shots_top):
    lx = 0.3 + i*6.55
    R(s, lx, 1.18, 6.35, 0.38, fill=col)
    T(s, title, lx+0.15, 1.21, 6.0, 0.32, sz=12, bold=True, color=WHITE, font="Calibri")
    if os.path.exists(SHOTS[key]):
        s.shapes.add_picture(SHOTS[key], Inches(lx+0.05), Inches(1.58), Inches(6.22), Inches(2.95))
    R(s, lx, 4.55, 6.35, 0.58, fill=DARK)
    T(s, desc, lx+0.15, 4.6, 6.15, 0.48, sz=10.5, color=LGRAY, font="Calibri", wrap=True)

# Bottom row: 3 smaller screenshots
shots_bot = [
    ("scanner",  "Attendance Scanner",
     YEL, "Live webcam · Blink/finger count · Confidence %"),
    ("movement", "Office Movement",
     PNK, "Track out-of-office requests and returns"),
    ("security", "Devices & Security",
     LBLU,"Manage active sessions and device logins"),
]
for i,(key,title,col,desc) in enumerate(shots_bot):
    lx = 0.3 + i*4.35
    R(s, lx, 5.18, 4.18, 0.34, fill=col)
    T(s, title, lx+0.1, 5.21, 3.95, 0.28, sz=11, bold=True,
      color=DARK if col==YEL else WHITE, font="Calibri")
    if os.path.exists(SHOTS[key]):
        s.shapes.add_picture(SHOTS[key], Inches(lx+0.05), Inches(5.54),
                             Inches(4.08), Inches(1.52))
    R(s, lx, 7.08, 4.18, 0.35, fill=DARK)
    T(s, desc, lx+0.1, 7.11, 3.98, 0.28, sz=9.5, color=LGRAY, font="Calibri")

# ═══════════════════════════════════════════════════════
# SLIDE 10 — RESULTS, FUTURE SCOPE & CONCLUSION
# ═══════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
bg(s); hdr(s, "Results · Future Scope · Conclusion", "Achievements · Roadmap · Summary")
logo(s); snum(s, 10)

# Results column
R(s, 0.3, 1.18, 4.0, 5.6, fill=DARK, line=GRN, lw=1.0)
R(s, 0.3, 1.18, 4.0, 0.42, fill=GRN)
T(s, "✅  RESULTS", 0.5, 1.21, 3.6, 0.36, sz=13, bold=True, color=WHITE, font="Calibri")
results = [
    ("✔","Accurate Face Recognition","≥ 80% confidence threshold, real time"),
    ("✔","Anti-Spoofing Security","Blink + gesture prevents photo fraud"),
    ("✔","Real-Time Monitoring","Admin sees live attendance updates"),
    ("✔","Automated Reports","PDF + CSV generation in one click"),
    ("✔","Email Notifications","Present/Absent emails sent daily auto"),
    ("✔","Cloud Synchronization","MySQL sync via background daemon"),
    ("✔","Installable Exe","Full Windows installer (NSIS) ~452 MB"),
    ("✔","OTP Password Reset","6-digit code, 5 min expiry via SMTP"),
    ("✔","Account Security","Lockout after 5 failed login attempts"),
    ("✔","AI Analytics","Attendance, punctuality, productivity scores"),
]
for i,(ic,title,detail) in enumerate(results):
    R(s, 0.35, 1.68+i*0.41, 3.88, 0.37, fill=RGBColor(0x04,0x1C,0x06) if i%2==0 else DARK)
    T(s, ic+"  "+title, 0.5, 1.71+i*0.41, 2.2, 0.3, sz=10.5, bold=True, color=GRN, font="Calibri")
    T(s, detail,        2.7, 1.71+i*0.41, 1.4, 0.3, sz=9.5, color=LGRAY, font="Calibri", wrap=True)

# Future Scope
R(s, 4.55, 1.18, 4.35, 5.6, fill=DARK, line=YEL, lw=1.0)
R(s, 4.55, 1.18, 4.35, 0.42, fill=YEL)
T(s, "🚀  FUTURE SCOPE", 4.72, 1.21, 3.95, 0.36, sz=13, bold=True, color=DARK, font="Calibri")
futures = [
    ("📱","Mobile App","React Native companion app for attendance + leave"),
    ("📷","Multi-Camera","Multi-gate deployments, simultaneous feed support"),
    ("🧠","ArcFace Model","Replace dlib with deep-learning ArcFace/InsightFace"),
    ("📲","QR Backup","QR code fallback when face recognition fails"),
    ("☁","Cloud-First","Full backend on cloud, Electron as thin client"),
    ("🎭","Mask Detection","Alert admin when employee mask blocks face"),
    ("🎙","Voice Biometrics","Voice as secondary liveness verification factor"),
    ("📊","HR Integration","Export to payroll/HRMS systems via API"),
    ("🔔","WebSocket Push","Live real-time attendance dashboard updates"),
    ("🐧","Linux / Mac","AppImage and DMG build targets for cross-platform"),
]
for i,(ic,title,desc) in enumerate(futures):
    R(s, 4.6, 1.68+i*0.41, 4.23, 0.37, fill=RGBColor(0x1C,0x14,0x00) if i%2==0 else DARK)
    T(s, ic+" "+title, 4.72, 1.71+i*0.41, 1.55, 0.3, sz=10.5, bold=True, color=YEL, font="Calibri")
    T(s, desc,         6.27, 1.71+i*0.41, 2.4,  0.3, sz=9.5, color=LGRAY, font="Calibri", wrap=True)

# Conclusion
R(s, 9.15, 1.18, 3.88, 3.78, fill=DARK, line=BLU, lw=1.0)
R(s, 9.15, 1.18, 3.88, 0.42, fill=BLU)
T(s, "📋  CONCLUSION", 9.32, 1.21, 3.5, 0.36, sz=13, bold=True, color=WHITE, font="Calibri")
T(s, (
    "The Smart Attendance System successfully combines:\n\n"
    "  • Face Recognition (128-D dlib embeddings)\n"
    "  • MediaPipe Liveness Detection\n    (Eye Blink + 5-Finger Gesture)\n"
    "  • Flask REST API Backend\n"
    "  • React.js Frontend (Electron)\n"
    "  • SQLite + MySQL dual database\n\n"
    "to deliver a secure, intelligent, and fully automated attendance management solution "
    "that eliminates proxy attendance and manual record-keeping."
), 9.28, 1.68, 3.68, 3.2, sz=10.5, color=WHITE, font="Calibri", wrap=True)

# Thank You card
R(s, 9.15, 5.1, 3.88, 1.68, fill=DBL)
T(s, "Thank You!", 9.15, 5.22, 3.88, 0.55,
  sz=24, bold=True, color=WHITE, align=PP_ALIGN.CENTER, font="Calibri")
T(s, "Questions & Answers", 9.15, 5.82, 3.88, 0.3,
  sz=13, italic=True, color=LBLU, align=PP_ALIGN.CENTER, font="Calibri")
T(s, "Manas Kumar Rana  ·  OCAC  ·  2026", 9.15, 6.22, 3.88, 0.3,
  sz=10.5, color=LGRAY, align=PP_ALIGN.CENTER, font="Calibri")
T(s, "Guide: Sambit Subhasish Sahu", 9.15, 6.55, 3.88, 0.28,
  sz=10, italic=True, color=LGRAY, align=PP_ALIGN.CENTER, font="Calibri")

# ── Save ──────────────────────────────────────────────────────────────────────
prs.save(OUT)
print(f"[SUCCESS] PPT saved:\n  {OUT}")
print(f"  Slides: 10  |  Size: {os.path.getsize(OUT):,} bytes")
