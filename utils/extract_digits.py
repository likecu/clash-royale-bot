import cv2
import os
import numpy as np

# Configuration
SOURCE_IMG = "assets/debug/end_screen_v2.png"
OUTPUT_DIR = "assets/templates/digits"

if not os.path.exists(OUTPUT_DIR):
    os.makedirs(OUTPUT_DIR)

img = cv2.imread(SOURCE_IMG)
if img is None:
    print(f"Error: Could not load {SOURCE_IMG}")
    exit()

h, w = img.shape[:2]

# Crop Time Area (Top Right)
# Based on inspect_time_area.py: x1=0.80, x2=0.98, y1=0.02, y2=0.08
x1 = int(w * 0.60) 
x2 = int(w * 0.85)
y1 = int(h * 0.02)
y2 = int(h * 0.055)

crop = img[y1:y2, x1:x2]
cv2.imwrite(os.path.join(OUTPUT_DIR, "debug_time_crop.png"), crop)

# Preprocess
gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
# Adaptive Thresholding to handle variable background lighting
# Block size: 31 (Larger for thick text), C: 2 (Offset)
thresh = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
                               cv2.THRESH_BINARY, 31, 2)

# Adaptive Thresholding results in Black Text on White BG if BG is vast?
# Or maybe the "Sky" is white.
# Let's Invert so Text is White (255) and BG is Black (0).
thresh = cv2.bitwise_not(thresh)

# Erode (now Dilate, since we inverted?)
# If text is White, we want to THIN it? Use Erode.
kernel = np.ones((2,2), np.uint8)
thresh = cv2.erode(thresh, kernel, iterations=1)

cv2.imwrite(os.path.join(OUTPUT_DIR, "debug_time_thresh.png"), thresh)

# Find Contours
# Since contours failed to separate digits (they might be touching or have glow), 
# we use Vertical Projection Profile to slice them.

# Auto-trim vertical borders (remove rows that are mostly white or black)
h_thresh, w_thresh = thresh.shape

# Here we suspect white blocks.
# Calc horizontal projection
h_proj = np.sum(thresh, axis=1) # Shape (h,)
w_full = w_thresh * 255

# If a row is > 90% white, it's likely a border or background glow.
# However, text is also white.
# Text rows will have alternating white/black.
# A solid white line will be 100% white.
# Let's count non-zeros.
non_zero_per_row = cv2.countNonZero(thresh) # This is global.
# Let's use numpy
row_white_pixels = np.count_nonzero(thresh, axis=1)

y_start, y_end = 0, h_thresh
# Trim top
for y in range(h_thresh):
    if row_white_pixels[y] < w_thresh * 0.9: # If NOT full white line
        y_start = y
        break
# Trim bottom
for y in range(h_thresh-1, -1, -1):
    if row_white_pixels[y] < w_thresh * 0.9:
        y_end = y + 1
        break

print(f"Trimming Vertical: {y_start} to {y_end} (Original H: {h_thresh})")
thresh = thresh[y_start:y_end, :]

# Re-calc dimensions
h_thresh, w_thresh = thresh.shape
vertical_projection = np.sum(thresh, axis=0)

# Debug
print(f"Vertical Projection (After Trim): {vertical_projection}")

# 2. Find gaps
# Use a dynamic threshold based on the minimum values in the projection
# min_val = np.min(vertical_projection)
# gap_threshold = max(255 * 2, min_val + 255) # Allow slightly more than min
gap_threshold = 100 # Allow very faint signal
is_digit = vertical_projection > gap_threshold

segments = []
start = -1

for x in range(w_thresh):
    if is_digit[x]:
        if start == -1:
            start = x
    else:
        if start != -1:
            segments.append((start, x))
            start = -1

if start != -1:
    segments.append((start, w_thresh))

print(f"Found {len(segments)} segments using projection.")

# Save segments
digit_map = {0: "2", 1: "colon", 2: "4", 3: "2_duplicate"} # Guessing the order for "2:42"

for i, (x1, x2) in enumerate(segments):
    width = x2 - x1
    if width < 3: continue # Keep small dots for colon
    
    print(f"Segment {i} at X=[{x1}, {x2}] (Width: {width})")
    
    roi = thresh[:, x1:x2]
    
    # Trim vertical empty space
    # Horizontal projection
    horiz_proj = np.sum(roi, axis=1)
    y_is_digit = horiz_proj > 0
    y_start, y_end = -1, -1
    for y in range(h_thresh):
        if y_is_digit[y]:
            if y_start == -1: y_start = y
            y_end = y + 1
            
    if y_start != -1:
        roi = roi[y_start:y_end, :]

    filename = os.path.join(OUTPUT_DIR, f"seg_{i}.png")
    cv2.imwrite(filename, roi)
    print(f"Saved {filename} (Width: {x2-x1})")
    
    # If we are confident, try to name them
    if i < len(digit_map):
        name = digit_map[i]
        cv2.imwrite(os.path.join(OUTPUT_DIR, f"{name}.png"), roi)

