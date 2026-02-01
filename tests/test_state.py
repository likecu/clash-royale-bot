import cv2
import os
import sys

# Add project root to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils import config
from core.vision import VisionModule
from core.state_machine import GameStateMachine, GameState

def test_idle_state():
    print("Testing IDLE State Detection...")
    
    # Load debug image
    img_path = os.path.join(config.DEBUG_DIR, "test_capture.png")
    if not os.path.exists(img_path):
        print(f"Skipping test: {img_path} not found.")
        return

    frame = cv2.imread(img_path)
    if frame is None:
        print("Failed to load debug image.")
        return

    # Init modules
    vision = VisionModule()
    sm = GameStateMachine(vision)

    # Detect
    # state = sm.update(frame)
    # print(f"Detected State: {state}")
    
    # DEBUG: Check Raw Scores
    print("DEBUG: Checking template scores...")
    for name in vision.templates:
        result = cv2.matchTemplate(frame, vision.templates[name], cv2.TM_CCOEFF_NORMED)
        min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)
        print(f"Template '{name}': Max Score = {max_val:.4f} at {max_loc}")

    # Assert
    # Note: test_capture.png had a popup, so it might obscure the battle button? 
    # Or checks might fail if the button is covered. 
    # Let's see what happens. The user said "Main Interface", but there was a popup.
    # If detection fails, we know we need to handle popups (or find the close button).
    
    # Ideally should be IDLE if battle button is visible, or maybe UNKNOWN if obscured.
    
if __name__ == "__main__":
    test_idle_state()
