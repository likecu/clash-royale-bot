import os
import cv2
import numpy as np
import json
import shutil
from core.recorder import DataRecorder
from utils import config

def test_recorder():
    print("Testing DataRecorder...")
    
    # 1. Setup
    recorder = DataRecorder()
    print(f"Match ID: {recorder.match_id}")
    print(f"Data Dir: {recorder.data_dir}")
    print(f"Logs Dir: {recorder.logs_dir}")
    print(f"Images Dir: {recorder.images_dir}")
    
    # Clean previous test data if it's junk (optional, but good for reliable test)
    # matching the uuid format might be hard, so just proceed.
    
    # 2. Simulate Data
    # Create a dummy black image
    dummy_frame = np.zeros((500, 500, 3), dtype=np.uint8) 
    cv2.putText(dummy_frame, "TEST FRAME", (50, 250), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
    
    state_info = {
        "elixir": 10,
        "time": 60,
        "state": "BATTLE"
    }
    
    action_data = {
        "card_slot": 1,
        "card_pos": (0.5, 0.8),
        "deploy_pos": (0.2, 0.4)
    }
    
    # 3. Log Action
    recorder.log_action(dummy_frame, state_info, action_data)
    print("Action logged.")
    
    # 4. Verify File Existence
    log_file = recorder.log_file_path
    if not os.path.exists(log_file):
        print(f"❌ Log file not found at {log_file}")
        return
    
    with open(log_file, 'r') as f:
        line = f.readline()
        data = json.loads(line)
        
    print("✅ Log file read successfully.")
    
    image_path = data['image_path']
    if not os.path.exists(image_path):
         print(f"❌ Image file not found at {image_path}")
         return
         
    print(f"✅ Image file found at {image_path}")
    
    # 5. Verify Content
    if data['state']['elixir'] == 10 and data['action']['card_slot'] == 1:
        print("✅ Log content matches.")
    else:
        print("❌ Log content verification failed.")
        print(data)

    print("\nTest Complete.")

if __name__ == "__main__":
    test_recorder()
