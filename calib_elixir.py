import cv2
import os
import numpy as np

# Load the latest capture
img_path = "/Users/aaa/.gemini/antigravity/brain/08ea78e4-6726-433a-8370-cd37d4541d98/uploaded_media_1769950850928.png"
if not os.path.exists(img_path):
    print(f"Error: {img_path} not found.")
    exit()

img = cv2.imread(img_path)
h, w, _ = img.shape
print(f"Image Shape: {img.shape}")

# Scan from bottom up to find the pink bar
# Pink definition: R > 130, B > 130, G < 180 (Roughly)
# Let's count pink pixels per row

best_y = -1
max_pink = 0

print("Scanning for Elixir Bar (Pink)...")

for y in range(h - 1, int(h * 0.7), -1):
    row = img[y, :] # Shape (w, 3)
    
    # Vectorized check
    # BGR format
    b = row[:, 0]
    g = row[:, 1]
    r = row[:, 2]
    
    # Mask
    # R > 130 & B > 130 & G < 180 & (R-G > 30) & (B-G > 30)
    pink_mask = (r > 130) & (b > 130) & (g < 180) & ((r - g.astype(int)) > 30) & ((b - g.astype(int)) > 30)
    
    pink_count = np.sum(pink_mask)
    if pink_count > max_pink:
        max_pink = pink_count
        best_y = y

    # if pink_count > 10:
    #     print(f"Row {y}: Pink Pixels = {pink_count}")

if best_y != -1:
    print(f"Found Best Row: Y={best_y} (Pink Pixels: {max_pink})")
    print(f"Relative Y: {best_y / h:.4f}")
    
    # Print sample colors from that row
    center_x = w // 2
    b, g, r = img[best_y, center_x]
    print(f"Sample Center Color (Row {best_y}): R={r}, G={g}, B={b}")
else:
    print("No significant pink row found.")
