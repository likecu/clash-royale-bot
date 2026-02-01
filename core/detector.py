import Quartz
import numpy as np
import cv2
import Cocoa
import subprocess
import os
from AppKit import NSRunningApplication, NSApplicationActivateIgnoringOtherApps
from utils import config

class WindowDetector:
    def __init__(self):
        self.window_id = None
        self.window_pid = None
        self.bounds = None # {'x', 'y', 'width', 'height'}
        self.title = None

    def focus_window(self):
        """
        Brings the target application to the front using PID.
        """
        if not self.window_pid:
            return

        try:
            app = NSRunningApplication.runningApplicationWithProcessIdentifier_(self.window_pid)
            if app:
                success = app.activateWithOptions_(NSApplicationActivateIgnoringOtherApps)
                # if success:
                #     print(f"Focused window via PID: {self.window_pid}")
            else:
                # Fallback to AppleScript if PID lookup fails
                script = 'tell application "WeChat" to activate'
                subprocess.run(["osascript", "-e", script], check=True, capture_output=True)
        except Exception as e:
            print(f"Focus Error: {e}")

    def find_window(self, owner_name=config.WINDOW_OWNER):
        """
        Finds the WeChat window. 
        Returns True if found, False otherwise.
        """
        # kCGWindowListOptionOnScreenOnly = 1
        # kCGNullWindowID = 0
        options = Quartz.kCGWindowListOptionOnScreenOnly
        window_list = Quartz.CGWindowListCopyWindowInfo(options, Quartz.kCGNullWindowID)

        candidates = []
        for window in window_list:
            owner = window.get('kCGWindowOwnerName', '')
            title = window.get('kCGWindowName', '')
            
            # 过滤只保留 WeChat 相关的窗口
            # 注意: 小程序窗口的 Owner 也是 WeChat，Title 可能是小程序的名字
            if owner_name in owner:
                # 过滤掉一些明显不是游戏窗口的条目 (大小为0或极小)
                bounds = window.get('kCGWindowBounds', {})
                if bounds.get('Width', 0) < 100 or bounds.get('Height', 0) < 100:
                    continue
                
                candidates.append({
                    'id': window.get('kCGWindowNumber'),
                    'pid': window.get('kCGWindowOwnerPID'),
                    'title': title,
                    'owner': owner,
                    'bounds': bounds,
                    'layer': window.get('kCGWindowLayer', 0)
                })

        if not candidates:
            print(f"Warning: No windows found with owner '{owner_name}'.")
            return False

        # 简单的启发式选择: 
        # 1. 优先排除主窗口 (通常宽 > 高)
        # 2. 寻找 Aspect Ratio 符合手机竖屏 (9:16 ~ 0.56) 的窗口
        # 3. 如果有多个，选最大的
        
        game_candidates = []
        for c in candidates:
            width = c['bounds'].get('Width', 0)
            height = c['bounds'].get('Height', 0)
            if height == 0: continue
            
            aspect_ratio = width / height
            # 宽比高小，且不是极细的条
            if 0.4 < aspect_ratio < 0.9:
                game_candidates.append(c)
        
        if game_candidates:
            best_window = max(game_candidates, key=lambda x: x['bounds']['Width'] * x['bounds']['Height'])
            print(f"Found Game Window candidate among {len(game_candidates)} vertical windows.")
        else:
            # Fallback to largest if no vertical window found
            print("No vertical window found, falling back to largest window.")
            best_window = max(candidates, key=lambda x: x['bounds']['Width'] * x['bounds']['Height'])
        
        self.window_id = best_window['id']
        self.window_pid = best_window['pid']
        self.bounds = best_window['bounds']
        self.title = best_window['title']
        
        print(f"Locked Window: ID={self.window_id}, Owner='{self.title or best_window['owner']}', Bounds={self.bounds}")
        return True

    def refresh_bounds(self):
        """
        Refreshes the bounds of the currently locked window.
        Returns True if successful, False if window invalid/gone.
        """
        if self.window_id is None:
            return False
            
        options = Quartz.kCGWindowListOptionIncludingWindow
        # Use our specific window ID
        window_list = Quartz.CGWindowListCopyWindowInfo(options, self.window_id)
        
        for window in window_list:
            # Confirm it's the same window ID
            if window.get('kCGWindowNumber') == self.window_id:
                self.bounds = window.get('kCGWindowBounds', self.bounds)
                return True
                
        print("Warning: Locked window ID not found during refresh.")
        return False

    def capture(self):
        """
        Captures the screenshot of the locked window using the 'screencapture' CLI.
        This is slower but much more reliable than Quartz in restricted environments.
        """
        if self.window_id is None:
            print("Error: No window locked. Call find_window() first.")
            return None

        # Use a temporary file for the capture
        tmp_path = os.path.join(config.DEBUG_DIR, "capture_temp.png")
        
        try:
            # -l specifies the window ID
            # -o disables shadows (crucial for coordinate mapping)
            # -x prevents the camera sound
            subprocess.run(["screencapture", "-oxl", str(self.window_id), tmp_path], check=True, capture_output=True)
            
            image = cv2.imread(tmp_path)
            if image is None:
                print("Capture Error: screencapture produced an unreadable file.")
                return None
            
            return image
        except Exception as e:
            print(f"Capture Error (screencapture): {e}")
            return None

