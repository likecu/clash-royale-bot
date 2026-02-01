import cv2
import os
import sys

def ascii_art(img_path):
    img = cv2.imread(img_path, cv2.IMREAD_GRAYSCALE)
    if img is None:
        print(f"Error: {img_path}")
        return

    h, w = img.shape
    scale = 1.0
    # Downscale if too big
    if w > 80:
        scale = 80 / w
    
    new_w = int(w * scale)
    new_h = int(h * scale * 0.5) # Char aspect ratio
    
    resized = cv2.resize(img, (new_w, new_h))
    
    ascii_chars = [" ", ".", "*", "#"]
    
    print(f"--- {os.path.basename(img_path)} ---")
    for y in range(new_h):
        line = ""
        for x in range(new_w):
            val = resized[y, x]
            idx = int(val / 255 * (len(ascii_chars) - 1))
            line += ascii_chars[idx]
        print(line)
    print("\n")

if __name__ == "__main__":
    folder = "assets/templates/digits"
    files = sorted([f for f in os.listdir(folder) if f.startswith("seg_")])
    for f in files:
        ascii_art(os.path.join(folder, f))
