import cv2
import os

img_path = "assets/templates/digits/debug_time_thresh.png"
if not os.path.exists(img_path):
    print("Error: Image not found.")
    exit()

img = cv2.imread(img_path, cv2.IMREAD_GRAYSCALE)
h, w = img.shape
print(f"Debug Image Size: {w}x{h}")

# Downscale significantly for terminal viewing
scale = 160 / w # Try to fit in 160 chars width
new_w = int(w * scale)
new_h = int(h * scale * 0.5)

resized = cv2.resize(img, (new_w, new_h))
ascii_chars = [" ", ".", "*", "#"]

print(f"--- Full Threshold Image ---")
for y in range(new_h):
    line = ""
    for x in range(new_w):
        val = resized[y, x]
        idx = int(val / 255 * (len(ascii_chars) - 1))
        line += ascii_chars[idx]
    print(line)
