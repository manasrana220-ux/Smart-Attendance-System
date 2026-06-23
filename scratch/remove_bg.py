from rembg import remove
from PIL import Image
import os

ROOT       = r'c:\Users\ASUS\OneDrive\Desktop\Smart_Attedance'
SOURCE_PNG = r'C:\Users\ASUS\.gemini\antigravity-ide\brain\2d9e34e0-9bca-4c09-a1b6-6c478f6db5f7\smart_attend_icon_1782071936103.png'
ICO_OUT    = os.path.join(ROOT, 'frontend', 'public', 'favicon.ico')
PNG_OUT    = os.path.join(ROOT, 'frontend', 'public', 'favicon.png')
PNG256_OUT = os.path.join(ROOT, 'frontend', 'public', 'icon.png')
SIZES = [16, 24, 32, 48, 64, 128, 256]

print("[1/3] Removing background using rembg...")
input_img = Image.open(SOURCE_PNG)
# Use rembg to strip the white/square background entirely
output_img = remove(input_img)

w, h = output_img.size
side = max(w, h)
square = Image.new('RGBA', (side, side), (0, 0, 0, 0))
square.paste(output_img, ((side-w)//2, (side-h)//2))

print("[2/3] Generating multi-size ICO...")
icon_images = []
for s in SIZES:
    resized = square.resize((s, s), Image.LANCZOS)
    icon_images.append(resized)

# Save multi-size ICO
icon_images[-1].save(
    ICO_OUT,
    format='ICO',
    append_images=icon_images[:-1]
)
print(f"  -> Saved {ICO_OUT} (size: {os.path.getsize(ICO_OUT)} bytes)")

print("[3/3] Generating PNG fallbacks...")
square.resize((512, 512), Image.LANCZOS).save(PNG_OUT, 'PNG')
square.resize((256, 256), Image.LANCZOS).save(PNG256_OUT, 'PNG')

print("Done! Background removed and icons updated.")
