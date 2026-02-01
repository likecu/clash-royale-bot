import time
import random
from core.state_machine import GameState
from utils import config

import cv2
import os
import numpy as np
from core.recorder import DataRecorder

class BotAgent:
    def __init__(self, controller, vision):
        self.controller = controller
        self.vision = vision
        self.last_action_time = 0
        self.action_delay = 2.0 # Standard delay between actions
        self.card_slot_index = 0  # Track which card slot to use next
        
        self.collect_data = True
        self.recorder = DataRecorder()


    def run_cycle(self, frame, state):
        """
        Executes one cycle of the bot logic based on the current state.
        """
        if time.time() - self.last_action_time < self.action_delay:
            return

        if state == GameState.IDLE:
            print("[Agent] State: IDLE. Looking for Battle button...")
            target = self.vision.find_template(frame, 'begin') or self.vision.find_template(frame, 'battle_button')
            if target:
                self.controller.click_template_match(target, (frame.shape[1], frame.shape[0]))
                self.last_action_time = time.time()
                
        elif state == GameState.CHEST:
            print("[Agent] State: CHEST. Opening...")
            target = self.vision.find_template(frame, 'chest_button')
            if target:
                self.controller.click_template_match(target, (frame.shape[1], frame.shape[0]))
                self.last_action_time = time.time()

        elif state == GameState.END:
            print("[Agent] State: END. Returning to menu...")
            target = self.vision.find_template(frame, 'end_button', threshold=0.6)
            if target:
                self.controller.click_template_match(target, (frame.shape[1], frame.shape[0]))
                self.last_action_time = time.time()
                
        elif state == GameState.BATTLE:
            elixir = self._detect_elixir(frame)
            print(f"[Agent] State: BATTLE. Elixir: {elixir:.1f}")
            
            # Strategy: Play a card if elixir is high enough
            # Randomize threshold slightly to avoid predictable patterns
            play_threshold = random.randint(6, 9)
            
            if elixir >= play_threshold:
                # Use calibrated coordinates from config
                card_slots = config.CARD_SLOTS
                
                # Strategy: Cycle through cards 1, 2, 3, 4
                slot = card_slots[self.card_slot_index]
                
                # Increment slot index (0 -> 1 -> 2 -> 3 -> 0)
                self.card_slot_index = (self.card_slot_index + 1) % 4
                
                # Deploy above King's Tower as requested
                pos = config.DEPLOY_POSITIONS["king_tower_front"]
                
                print(f"[Agent] Elixir {elixir} >= {play_threshold}. Playing card from slot {self.card_slot_index + 1} to {pos}")
                
                # Two-step click: Select card -> Deploy
                # Use click(rel_x, rel_y) directly with ratio coordinates
                
                if self.collect_data:
                    state_info = {
                        "elixir": elixir,
                        "state": "BATTLE"
                    }
                    action_data = {
                        "card_slot": self.card_slot_index, # Log the index 0-3
                        "card_pos": slot,
                        "deploy_pos": pos
                    }
                    print(f"[Recorder] Logging action: Slot {self.card_slot_index} -> {pos}")
                    self.recorder.log_action(frame, state_info, action_data)
                
                self.controller.click(slot[0], slot[1])
                time.sleep(0.3)
                self.controller.click(pos[0], pos[1])

                
                self.last_action_time = time.time()
        elif state == GameState.UNKNOWN:
            # print("[Agent] State: UNKNOWN. Waiting...")
            pass

    def _detect_elixir(self, frame):
        """
        Detects elixir count by sampling the pink bar colors.
        Calibrated for 540x1024 resolution.
        """
        h, w = frame.shape[:2]
        
        # Dynamic Elixir Bar Detection
        # Scan bottom 10% to find the row with the most pink pixels
        start_row = int(h * 0.90)
        end_row = int(h * 0.995)
        step = max(1, (end_row - start_row) // 10)
        
        best_y = int(h * 0.9834) # default fallback
        max_pink_score = 0
        
        for y in range(start_row, end_row, step):
             if y >= h: continue
             pink_score = 0
             # Rapid sampling
             for x in range(10, w - 10, 20):
                 b, g, r = frame[y, x]
                 r, g, b = int(r), int(g), int(b)
                 if r > 130 and b > 130 and g < 180:
                      if (r - g > 30) and (b - g > 30):
                           pink_score += 1
             
             if pink_score > max_pink_score:
                 max_pink_score = pink_score
                 best_y = y
        
        # If no pink found at all, might not be in battle or bar is empty/grey, use default
        if max_pink_score == 0:
             # print("[Agent] Warning: No elixir bar found, using default Y")
             best_y = int(h * 0.9834)
             
        bar_y = best_y
        
        # Calibrated Relative Coordinates for X (still relying on ratio)
        # X Start: 56/540 = 0.1037
        # X End: 495/540 = 0.9167
        
        start_x_rel = 0.1037
        end_x_rel = 0.9167
        
        bar_x_start = int(w * start_x_rel)
        bar_x_end = int(w * end_x_rel)
        
        elixir = 0
        debug_samples = []
        
        # Create a debug frame copy to draw on
        debug_frame = frame.copy()
        
        # Calculate full bar width and single segment width
        total_width = bar_x_end - bar_x_start
        segment_width = total_width / 10.0

        # Scan from 10 down to 1 (Right to Left)
        # The highest index that is Pink determines the elixir count.
        for i in range(9, -1, -1): # 9, 8, ... 0
            # Sample point for each elixir segment (Center of the segment)
            sample_x = int(bar_x_start + (i + 0.5) * segment_width)
            
            if sample_x >= w: continue
            
            # Area Sampling: 10x4 box to catch pink even if off-center or in noise
            box_w = 10
            box_h = 4
            
            y_start = max(0, bar_y - box_h // 2)
            y_end = min(h, bar_y + box_h // 2)
            x_start = max(0, sample_x - box_w // 2)
            x_end = min(w, sample_x + box_w // 2)
            
            roi = frame[y_start:y_end, x_start:x_end]
            if roi.size == 0:
                is_pink = False
            else:
                # Count pink pixels
                b_chan = roi[:, :, 0]
                g_chan = roi[:, :, 1]
                r_chan = roi[:, :, 2]
                
                # Threshold: R > 140, B > 140, G < 180
                mask = (r_chan > 140) & (b_chan > 140) & (g_chan < 180)
                pink_count = np.sum(mask)
                total_pixels = roi.shape[0] * roi.shape[1]
                
                # If > 20% pixels are pink, count it
                is_pink = pink_count > (total_pixels * 0.20)
                
                debug_samples.append(f"Seg{i+1}:P{pink_count}/{total_pixels}")

            if is_pink:
                elixir = i + 1
                color = (0, 255, 0) # Green circle relative to PINK
                # Draw debug for this found segment
                cv2.rectangle(debug_frame, (x_start, y_start), (x_end, y_end), color, 1)
                cv2.circle(debug_frame, (sample_x, bar_y), 4, color, -1)
                
                # Optimization: Once we find the highest pink bar, breaks. 
                # (Unless we want to debug all of them, but performance-wise break is better)
                # But for debugging logs, we might want to check them all? 
                # Let's break to be efficient and because logical structure dictates it.
                # However, to populate 'debug_samples' fully, we might need to iterate all?
                # No, logging Seg 10 down to X is fine.
                break 
            else:
                color = (0, 0, 255) # Red circle
                cv2.rectangle(debug_frame, (x_start, y_start), (x_end, y_end), color, 1)

        # Save debug image every time for now (or when 0) to verify
        print(f"[DEBUG] Elixir {elixir}. Scanned (Reverse): {', '.join(debug_samples)}")
             
        debug_dir = config.DEBUG_DIR
        if not os.path.exists(debug_dir):
            os.makedirs(debug_dir)
        debug_path = os.path.join(debug_dir, "debug_battle_elixir.png")
        cv2.imwrite(debug_path, debug_frame)
            
        return elixir

