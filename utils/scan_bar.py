import cv2
import numpy as np

def scan_for_bar(image_path):
    img = cv2.imread(image_path)
    if img is None: return

    height, width, _ = img.shape
    # Focus on the bottom 20%
    bottom_part = img[int(height*0.8):, :]
    
    # Simple brightness threshold to find UI elements
    gray = cv2.cvtColor(bottom_part, cv2.COLOR_BGR2GRAY)
    _, thresh = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY)
    
    # Save for manual inspection if needed
    cv2.imwrite("assets/debug/ui_thresh.png", thresh)
    
    # Look for the long horizontal bar
    contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    for cnt in contours:
        x, y, w, h = cv2.boundingRect(cnt)
        if w > width * 0.5 and 10 < h < 50:
            print(f"BATTLE_UI: Found potential Elixir Bar at relative Y={int(height*0.8)+y}, X={x}, W={w}, H={h}")
            # This is likely it.
            return (x, int(height*0.8)+y, w, h)
    return None

if __name__ == "__main__":
    scan_for_bar("assets/debug/battle_screen_ref.png")
