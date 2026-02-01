import cv2
import numpy as np

def sample_colors(image_path):
    img = cv2.imread(image_path)
    if img is None: return

    height, width, _ = img.shape
    print(f"Image Shape: {img.shape}")

    # Sample a vertical line in the middle of the bottom 20%
    x_mid = width // 2
    for y in range(int(height * 0.8), height, 20):
        bgr = img[y, x_mid]
        print(f"Sample at ({x_mid}, {y}): BGR={bgr}")

    # Sample a horizontal line near where we expect the elixir bar (e.g., y=1280)
    y_test = int(height * 0.94)
    for x in range(0, width, 50):
        bgr = img[y_test, x]
        # print(f"Sample at ({x}, {y_test}): BGR={bgr}")
        if bgr[2] > 150 and bgr[0] > 150: # High Red and Blue = Pink
             print(f"PINK FOUND at ({x}, {y_test}): {bgr}")

if __name__ == "__main__":
    sample_colors("assets/debug/battle_screen_ref.png")
