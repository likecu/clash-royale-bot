import time
import cv2
import os
from utils import config
from core.detector import WindowDetector
from core.vision import VisionModule
from core.state_machine import GameStateMachine, GameState
from core.controller import InputController
from core.agent import BotAgent

def main():
    print("Starting Clash Royale Bot...")
    print(f"Project Root: {config.PROJECT_ROOT}")
    
    # Initialize Modules
    detector = WindowDetector()
    vision = VisionModule()
    state_machine = GameStateMachine(vision)
    controller = InputController()
    agent = BotAgent(controller, vision)
    
    # 尝试寻找窗口
    print("Searching for WeChat window...")
    for i in range(5):
        if detector.find_window():
            break
        print(f"Retry {i+1}/5: Window not found. Sleeping 1s...")
        time.sleep(1)
    
    if not detector.window_id:
        print("Could not find WeChat window. Please ensure the Mini Program is open.")
        return

    print(f"Locked Window: {detector.title} (PID: {detector.window_pid})")
    controller.set_window_bounds(detector.bounds)
    controller.set_target_pid(detector.window_pid)
    detector.focus_window() # 置顶窗口
    print("Bot initialized successfully. (Press Ctrl+C to stop)")
    
    last_heartbeat = 0
    frame_count = 0
    
    try:
        while True:
            # Main Game Loop
            start_time = time.time()
            
            # 1. Capture
            print("DEBUG: Before Capture")
            frame = detector.capture()
            print(f"DEBUG: After Capture. Frame is None: {frame is None}")
            
            if frame is not None:
                # 2. State Recognition
                print("DEBUG: Before StateMachine Update")
                state = state_machine.update(frame)
                print(f"DEBUG: After StateMachine Update. State: {state.value}")
                
                # Check Time if in Battle
                if state == GameState.BATTLE:
                    battle_time = vision.get_battle_time(frame)
                    print(f"[Battle] Time Remaining: {battle_time}")
                
                # 3. Agent Execution
                print("DEBUG: Before Agent Cycle")
                
                # Refresh Window Bounds (Dynamic Positioning)
                if detector.refresh_bounds():
                    controller.set_window_bounds(detector.bounds)
                
                agent.run_cycle(frame, state)
                print("DEBUG: After Agent Cycle")
                
                frame_count += 1
                
                # Diagnostic shape print every 5 seconds
                if time.time() - last_heartbeat > 5:
                    print(f"DEBUG: Frame shape: {frame.shape}")
            else:
                print("Frame capture failed.")

            # Heartbeat every 2 seconds
            if time.time() - last_heartbeat > 2:
                fps = frame_count / (time.time() - last_heartbeat if last_heartbeat > 0 else 1)
                print(f"[Heartbeat] State: {state_machine.current_state.value}, FPS: {fps:.1f}")
                last_heartbeat = time.time()
                frame_count = 0

            # Loop Pacing (Target ~10 FPS)
            elapsed = time.time() - start_time
            sleep_time = max(0, 0.1 - elapsed)
            time.sleep(sleep_time)
            
    except KeyboardInterrupt:
        print("\nStopping Bot...")

if __name__ == "__main__":
    main()
