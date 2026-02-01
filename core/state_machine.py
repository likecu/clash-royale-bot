from enum import Enum
import time

class GameState(Enum):
    UNKNOWN = "UNKNOWN" # 未知
    IDLE = "IDLE"       # 主界面 (有“对战”按钮)
    MATCHING = "MATCHING" # 匹配/加载中
    BATTLE = "BATTLE"   # 战斗中
    END = "END"         # 结束/结算
    CHEST = "CHEST"     # 开箱子

class GameStateMachine:
    def __init__(self, vision):
        self.vision = vision
        self.current_state = GameState.UNKNOWN
        self.last_state_change = time.time()
        self.last_debug_time = 0

    def update(self, frame):
        """
        Analyzes the frame and updates the current state.
        Returns the new state.
        """
        new_state = self._detect_state(frame)
        
        if time.time() - self.last_debug_time > 3:
            # Print scores for debugging
            scores = []
            for name in self.vision.templates:
                res = self.vision.find_template_with_score(frame, name)
                if res:
                    scores.append(f"{name}:{res[1]:.2f}")
            if scores:
                print(f"[Debug] Template Scores: {', '.join(scores)}")
            self.last_debug_time = time.time()

        if new_state != self.current_state:
            print(f"State Change: {self.current_state.value} -> {new_state.value}")
            self.current_state = new_state
            self.last_state_change = time.time()
            
        return self.current_state

    def _detect_state(self, frame):
        # Priority 1: Check for End Game (OK Button) - High Priority to exit screen
        if self.vision.find_template(frame, 'end_button', threshold=0.6):
            return GameState.END

        # Priority 2: Check for Chest (Open Button)
        if self.vision.find_template(frame, 'chest_button'):
            return GameState.CHEST
            
        # Priority 3: Check for Main Menu (Battle Button or Begin)
        if self.vision.find_template(frame, 'battle_button') or self.vision.find_template(frame, 'begin'):
            return GameState.IDLE
            
        # Priority 4: Battle Detection (Pixel-based Elixir check)
        if self._detect_battle_state(frame):
            return GameState.BATTLE

        return GameState.UNKNOWN

    def _detect_battle_state(self, frame):
        """
        Detects if we are in battle by checking for the Elixir bar (Pink/Purple).
        """
        if frame is None: return False
        
        h, w = frame.shape[:2]
        
        # Sampling Region: Bottom 15% of the screen where elixir bar is usually located
        # We look for a significant amount of Pink color.
        # Pink in CR is roughly: R > 150, B > 150, G < 100-150.
        
        # Scan a vertical range near the bottom (from 90% to 99% height)
        # This handles different aspect ratios where the bar might be higher or lower.
        start_row = int(h * 0.90)
        end_row = int(h * 0.995)
        step = max(1, (end_row - start_row) // 10) # check ~10 rows relative to the range
        
        scan_rows = range(start_row, end_row, step)
        
        for y in scan_rows:
            if y >= h: continue
            
            pink_count = 0
            total_samples = 0
            
            # Sample every 10th pixel horizontally
            for x in range(10, w - 10, 10):
                b, g, r = frame[y, x]
                r, g, b = int(r), int(g), int(b)
                
                # Check for Pink/Purple (Elixir color)
                # Strong Red and Blue, weaker Green
                if r > 130 and b > 130 and g < 180:
                    if (r - g > 30) and (b - g > 30):
                        pink_count += 1
                
                total_samples += 1
            
            # If ANY row has significant pink, we found the bar
            if total_samples > 0:
                ratio = pink_count / total_samples
                if ratio > 0.05: # >5% pink in this row
                   # if time.time() % 2 < 0.1:
                   #     print(f"[DEBUG] Battle Detected at Y={y}. Ratio={ratio:.2f}")
                   return True
                   
        return False
