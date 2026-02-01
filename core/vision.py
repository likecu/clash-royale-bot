import cv2
import numpy as np
import os
from utils import config
from core.digit_ocr import DigitRecognizer

class VisionModule:
    def __init__(self):
        self.templates = {}
        self.load_templates()
        self.digit_recognizer = DigitRecognizer() # Initialize digit recognizer

    def load_templates(self):
        path = os.path.join(config.TEMPLATES_DIR)
        # Auto-load all templates
        if os.path.exists(config.TEMPLATES_DIR):
            for f in os.listdir(config.TEMPLATES_DIR):
                if f.endswith(".png"):
                    name = os.path.splitext(f)[0]
                    self.load_template(name, f)
        else:
            print(f"Warning: Templates dir not found: {config.TEMPLATES_DIR}")
    
    def load_template(self, template_name, filename):
        """
        Loads a template image from assets/templates.
        """
        path = os.path.join(config.TEMPLATES_DIR, filename)
        if not os.path.exists(path):
            print(f"Error: Template not found at {path}")
            return False
            
        # cv2.imdecode is needed for paths with non-ascii characters usually, 
        # but standard imread might work fine on macOS. Using imdecode to be safe.
        image = cv2.imread(path)
        if image is None:
             print(f"Error: Failed to load image {path}")
             return False
             
        self.templates[template_name] = image
        return True

    def find_template_with_score(self, screen, template_name, scales=[0.5, 0.75, 1.0, 1.25, 1.5]):
        """
        Finds a template using multi-scale matching.
        Returns ((center_x, center_y), max_val, best_scale).
        """
        template = self.templates.get(template_name)
        if template is None or screen is None:
            return None

        best_score = -1
        best_loc = None
        best_scale = 1.0
        
        # Optimize: If screen is huge (Retina), resize it to base 540 width for speed/standardization
        # Or just try various scales of the TEMPLATE against the screen.
        # It's usually faster to resize the template (smaller) than the screen (larger).
        
        h_t, w_t = template.shape[:2]
        
        for scale in scales:
            # Resize template
            try:
                new_w = int(w_t * scale)
                new_h = int(h_t * scale)
                if new_w > screen.shape[1] or new_h > screen.shape[0]:
                    continue
                    
                resized_template = cv2.resize(template, (new_w, new_h))
                
                result = cv2.matchTemplate(screen, resized_template, cv2.TM_CCOEFF_NORMED)
                min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)
                
                if max_val > best_score:
                    best_score = max_val
                    # Calculate center on SCREEN
                    center_x = max_loc[0] + new_w // 2
                    center_y = max_loc[1] + new_h // 2
                    best_loc = (center_x, center_y)
                    best_scale = scale
            except Exception as e:
                # Ignore resize errors for very small scales
                pass

        if best_loc:
            return (best_loc, best_score, best_scale)
        return None

    def find_template(self, screen, template_name, threshold=0.7):
        """
        Finds a template in the screen image using multi-scale.
        Returns (x, y) center coordinates or None.
        """
        res = self.find_template_with_score(screen, template_name)
        if res and res[1] >= threshold:
            # print(f"[Vision] Found {template_name}: Score={res[1]:.2f}, Scale={res[2]:.2f}")
            return res[0]
        
        return None
        
    def get_battle_time(self, frame):
        """
        Extracts battle time from the frame using DigitRecognizer.
        Extracts the ROI first then recognizes.
        """
        if frame is None: return ""
        
        h, w = frame.shape[:2]
        # Crop ROI (Same as in extract_digits.py / test_time_recognition.py)
        # x1=0.60, x2=0.85, y1=0.02, y2=0.055
        x1 = int(w * 0.60) 
        x2 = int(w * 0.85)
        y1 = int(h * 0.02)
        y2 = int(h * 0.055)
        
        crop = frame[y1:y2, x1:x2]
        return self.digit_recognizer.recognize(crop)

