import cv2
import os

img_path = "assets/debug/end_screen_v2.png"
if not os.path.exists(img_path):
    print("Error: Image not found.")
    exit()

img = cv2.imread(img_path)
h, w, _ = img.shape
print(f"Size: {w}x{h}")

# Estimate Time Area: Top Right
# Try X: 80% to 95%, Y: 2% to 8%
x1 = int(w * 0.80)
x2 = int(w * 0.98)
y1 = int(h * 0.02)
y2 = int(h * 0.08)

crop = img[y1:y2, x1:x2]
cv2.imwrite("assets/debug/time_crop_debug.png", crop)
print(f"Saved crop to assets/debug/time_crop_debug.png. Size: {crop.shape}")

# Preprocess: Thresholding for white text
gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
# White text usually very bright (200+)
_, thresh = cv2.threshold(gray, 200, 255, cv2.THRESH_BINARY)
cv2.imwrite("assets/debug/time_crop_thresh.png", thresh)

# Calculate pixel density to see if we captured anything
non_zero = cv2.countNonZero(thresh)
print(f"White pixels in region: {non_zero}")
