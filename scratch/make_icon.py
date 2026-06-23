"""
Converts the generated PNG icon to a proper Windows .ico file
with all required sizes: 16, 24, 32, 48, 64, 128, 256 px.
Saves it to frontend/public/favicon.ico (used by electron-builder).
"""

from PIL import Image
import os
import shutil

# ── Paths ────────────────────────────────────────────────────────────────────
ROOT       = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE_PNG = r"C:\Users\ASUS\.gemini\antigravity-ide\brain\2d9e34e0-9bca-4c09-a1b6-6c478f6db5f7\smart_attend_icon_1782071936103.png"
ICO_OUT    = os.path.join(ROOT, "frontend", "public", "favicon.ico")
PNG_OUT    = os.path.join(ROOT, "frontend", "public", "favicon.png")   # also keep a PNG copy

# ── Sizes required for a proper Windows .ico ─────────────────────────────────
SIZES = [16, 24, 32, 48, 64, 128, 256]

print(f"[ICON] Loading source: {SOURCE_PNG}")
img = Image.open(SOURCE_PNG).convert("RGBA")

# Make the image perfectly square
w, h = img.size
side  = max(w, h)
square = Image.new("RGBA", (side, side), (0, 0, 0, 0))
square.paste(img, ((side - w) // 2, (side - h) // 2))

# Save as multi-resolution .ico
icons = []
for size in SIZES:
    resized = square.resize((size, size), Image.LANCZOS)
    icons.append(resized)

# Save ICO (primary icon used by Electron/Windows)
icons[0].save(
    ICO_OUT,
    format="ICO",
    sizes=[(s, s) for s in SIZES],
    append_images=icons[1:]
)
print(f"[ICON] ✓ favicon.ico saved → {ICO_OUT}")

# Also save a 512×512 PNG copy (used in browser tab and Electron tray)
square_512 = square.resize((512, 512), Image.LANCZOS)
square_512.save(PNG_OUT, format="PNG")
print(f"[ICON] ✓ favicon.png saved → {PNG_OUT}")

# Also copy a 256×256 version alongside for any electron fallback
png256_out = os.path.join(ROOT, "frontend", "public", "icon.png")
square.resize((256, 256), Image.LANCZOS).save(png256_out, format="PNG")
print(f"[ICON] ✓ icon.png (256×256) saved → {png256_out}")

print("\n[DONE] All icon files generated successfully!")
print("  Next step: run  npm run electron:build  inside the frontend folder to rebuild the installer.")
