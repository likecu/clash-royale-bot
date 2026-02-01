import cv2
import numpy as np

def detect_elixir_bar(image_path):
    img = cv2.imread(image_path)
    if img is None:
        print("Image not found")
        return

    # Convert to HSV for better color thresholding
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)

    # Typical CR Elixir Pink/Purple color range in HSV
    lower_pink = np.array([130, 50, 50])
    upper_pink = np.array([170, 255, 255])

    mask = cv2.inRange(hsv, lower_pink, upper_pink)
    
    # Find contours of the pink bar
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    potential_bars = []
    for cnt in contours:
        x, y, w, h = cv2.boundingRect(cnt)
        # Elixir bar is wide and short, located at the bottom
        if w > 100 and h > 5 and y > img.shape[0] * 0.7:
            potential_bars.append((x, y, w, h))
            print(f"Found Elixir Bar Candidate: x={x}, y={y}, w={w}, h={h}")

    if not potential_bars:
        print("No elixir bar found with current HSV range.")
        # Save mask for debugging
        cv2.imwrite("assets/debug/elixir_mask.png", mask)
    else:
        # Pick the one at the very bottom
        best_bar = max(potential_bars, key=lambda b: b[1])
        print(f"Propable Elixir Bar: {best_bar}")

if __name__ == "__main__":
    detect_elixir_bar("assets/debug/battle_screen_ref.png")
