import cv2
import numpy as np
import os
from utils import config

class DigitRecognizer:
    def __init__(self):
        self.templates = {}
        self.load_templates()

    def load_templates(self):
        path = os.path.join(config.ASSETS_DIR, "templates", "digits")
        if not os.path.exists(path):
            print(f"Warning: Digit templates not found at {path}")
            return
            
        for f in os.listdir(path):
            if f.endswith(".png") and not f.startswith("seg_") and not f.startswith("debug_"):
                name = os.path.splitext(f)[0]
                # Load as grayscale
                img = cv2.imread(os.path.join(path, f), cv2.IMREAD_GRAYSCALE)
                if img is not None:
                    self.templates[name] = img
        print(f"Loaded {len(self.templates)} digit templates: {list(self.templates.keys())}")

    def recognize(self, img_bgr):
        """
        Recognizes digits in the BGR image.
        Returns a string (e.g., "2:42").
        """
        if img_bgr is None: return ""
        
        # 1. Preprocess (Match extraction logic)
        gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
        
        # Adaptive Threshold (Block 31, C 2)
        thresh = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
                                       cv2.THRESH_BINARY, 31, 2)
        # Invert -> Text is White
        thresh = cv2.bitwise_not(thresh)
        # Erode -> Thin text
        kernel = np.ones((2,2), np.uint8)
        thresh = cv2.erode(thresh, kernel, iterations=1)
        
        # Debug save
        # cv2.imwrite("assets/debug/recognize_input_thresh.png", thresh)
        
        matches = []
        
        # 2. Match Templates
        for char, temp in self.templates.items():
            if temp is None: continue
            
            # Match
            res = cv2.matchTemplate(thresh, temp, cv2.TM_CCOEFF_NORMED)
            threshold = 0.6 # Confidence threshold
            
            loc = np.where(res >= threshold)
            for pt in zip(*loc[::-1]): # (x, y)
                # Store match: (x, char, probability)
                # We might get duplicates for same char nearby, so we need Non-Maximum Suppression
                score = res[pt[1], pt[0]]
                # Debug
                # print(f"Found {char} at {pt[0]},{pt[1]} score={score:.3f}")
                matches.append({'x': pt[0], 'y': pt[1], 'char': char, 'score': score, 'w': temp.shape[1]})

        if not matches:
            print("No matches found.")
            return ""

        # 3. Non-Maximum Suppression / Filter Duplicates
        # Sort by Score descending
        matches.sort(key=lambda m: m['score'], reverse=True)
        
        # Debug: Print top matches
        print(f"Top 10 matches (pre-NMS):")
        for m in matches[:10]:
             print(f"{m['char']} at {m['x']} score={m['score']:.3f}")

        final_matches = []
        for m in matches:
            # Check overlap with existing
            is_overlap = False
            for fm in final_matches:
                # If X distance is small (less than half width), consider it same digit
                if abs(m['x'] - fm['x']) < max(m['w'], fm['w']) / 2:
                    is_overlap = True
                    break
            
            if not is_overlap:
                final_matches.append(m)
        
        # 4. Sort by X to form string
        final_matches.sort(key=lambda m: m['x'])
        
        result = "".join([m['char'] for m in final_matches])
        
        # Replace 'colon' with ':'
        result = result.replace("colon", ":")
        
        return result
