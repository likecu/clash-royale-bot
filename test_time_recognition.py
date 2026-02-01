import cv2
from core.digit_ocr import DigitRecognizer

# Load Image
img_path = "assets/debug/end_screen_v2.png"
img = cv2.imread(img_path)

if img is None:
    print("Error: Image not found")
    exit()
    
# Crop manually since Agent handles cropping usually?
# No, DigitRecognizer expects the full image or the ROI?
# My implementation usage example: `ocr.recognize(roi)`
# So I should crop first.

h, w = img.shape[:2]
# Using the calibrated crop from extract_digits.py
x1 = int(w * 0.60) 
x2 = int(w * 0.85)
y1 = int(h * 0.02)
y2 = int(h * 0.055)

crop = img[y1:y2, x1:x2]
cv2.imwrite("assets/debug/test_recognition_crop.png", crop)

recognizer = DigitRecognizer()
result = recognizer.recognize(crop)

print(f"Recognized Time: '{result}'")

if "42" in result:
    print(f"SUCCESS: Recognized partial time '{result}'")
else:
    print(f"FAILURE: Expected '242' or '42', got '{result}'")
