import sys
import json

REQUIRED_PACKAGES = [
    "flask",
    "flask_cors",
    "cv2", # opencv-python
    "mediapipe",
    "face_recognition",
    "numpy",
    "pandas",
    "reportlab",
    "bcrypt"
]

def check_dependencies():
    missing = []
    for pkg in REQUIRED_PACKAGES:
        try:
            __import__(pkg)
        except ImportError:
            # Map module name back to common package name for error reporting
            if pkg == "cv2":
                missing.append("opencv-python")
            elif pkg == "PIL":
                missing.append("pillow")
            else:
                missing.append(pkg)
                
    if missing:
        print(json.dumps({"success": False, "missing": missing}))
        sys.exit(1)
    else:
        print(json.dumps({"success": True}))
        sys.exit(0)

if __name__ == "__main__":
    check_dependencies()
