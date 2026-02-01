import random
import subprocess
import pyautogui
import time
from AppKit import NSRunningApplication, NSApplicationActivateIgnoringOtherApps
from utils import config

class InputController:
    def __init__(self):
        # Fail-safe: Drag mouse to corner to abort
        pyautogui.FAILSAFE = True
        self.window_bounds = None # {'x', 'y', 'width', 'height'}
        self.target_pid = None

    def _activate_window(self):
        """
        Ensures the window is in focus before clicking using PID.
        """
        if not self.target_pid:
            # Fallback to name-based if PID not set
            try:
                script = 'tell application "WeChat" to activate'
                subprocess.run(["osascript", "-e", script], check=True, capture_output=True)
            except:
                pass
            return

        try:
            app = NSRunningApplication.runningApplicationWithProcessIdentifier_(self.target_pid)
            if app:
                app.activateWithOptions_(NSApplicationActivateIgnoringOtherApps)
        except Exception as e:
            print(f"Activation Error (PID {self.target_pid}): {e}")

    def set_target_pid(self, pid):
        """
        Sets the target PID for window activation.
        """
        self.target_pid = pid

    def set_window_bounds(self, bounds):
        """
        Updates the game window bounds to map relative coordinates.
        bounds: {'X': int, 'Y': int, 'Width': int, 'Height': int}
        """
        # Quartz bounds keys are capitalized: X, Y, Width, Height
        self.window_bounds = bounds

    def click(self, relative_x, relative_y):
        """
        Performs a click at a relative coordinate (0.0 - 1.0).
        """
        if not self.window_bounds:
            print("Error: Window bounds not set.")
            return

        self._activate_window() # Ensure focus
        
        x = self.window_bounds.get('X', 0)
        y = self.window_bounds.get('Y', 0)
        w = self.window_bounds.get('Width', 0)
        h = self.window_bounds.get('Height', 0)

        target_x = x + int(relative_x * w)
        target_y = y + int(relative_y * h)
        
        # Add small randomization
        target_x += random.randint(-5, 5)
        target_y += random.randint(-5, 5)

        print(f"Clicking at ({target_x}, {target_y}) [Rel: {relative_x:.2f}, {relative_y:.2f}]")
        
        if config.DRY_RUN:
            print(f"[DRY RUN] Click at ({target_x}, {target_y})")
            return

        pyautogui.click(target_x, target_y)

    def click_template_match(self, match_center, image_size=None):
        """
        Clicks the center of a template match result.
        match_center: (x, y) pixels relative to the image.
        image_size: (width, height) pixels of the source image.
        """
        if not self.window_bounds: return

        self._activate_window()

        win_x = self.window_bounds.get('X', 0)
        win_y = self.window_bounds.get('Y', 0)
        win_w = self.window_bounds.get('Width', 0)
        win_h = self.window_bounds.get('Height', 0)

        # Scale pixels back to points
        scale_x = 1.0
        scale_y = 1.0
        if image_size:
            scale_x = win_w / image_size[0]
            scale_y = win_h / image_size[1]
        
        target_x = win_x + int(match_center[0] * scale_x)
        target_y = win_y + int(match_center[1] * scale_y)
        
        # Random offset
        target_x += random.randint(-5, 5)
        target_y += random.randint(-5, 5)

        print(f"Clicking Template Match (Scaled) at ({target_x}, {target_y}) [Scale: {scale_x:.2f}]")

        if config.DRY_RUN:
            print(f"[DRY RUN] Move to ({target_x}, {target_y})")
            pyautogui.moveTo(target_x, target_y, duration=0.5)
            return

        # Move first for user visibility
        pyautogui.moveTo(target_x, target_y, duration=0.3)
        time.sleep(0.2)
        pyautogui.click()


