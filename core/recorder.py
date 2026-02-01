import os
import cv2
import json
import time
import uuid
from utils import config

class DataRecorder:
    def __init__(self):
        self.match_id = str(uuid.uuid4())
        self.data_dir = config.DATA_DIR
        self.images_dir = os.path.join(self.data_dir, "images")
        self.logs_dir = os.path.join(self.data_dir, "logs")
        
        self._ensure_dirs()
        self.log_file_path = os.path.join(self.logs_dir, f"{self.match_id}.jsonl")
        
    def _ensure_dirs(self):
        if not os.path.exists(self.images_dir):
            os.makedirs(self.images_dir)
        if not os.path.exists(self.logs_dir):
            os.makedirs(self.logs_dir)
            
    def log_action(self, frame, state_info, action):
        """
        Log a single action step.
        :param frame: The image frame (numpy array)
        :param state_info: Dictionary containing 'elixir', 'time', etc.
        :param action: Dictionary containing 'card_index', 'position', etc.
        """
        timestamp = time.time()
        filename = f"{self.match_id}_{int(timestamp * 1000)}.jpg"
        image_path = os.path.join(self.images_dir, filename)
        
        # Save image
        cv2.imwrite(image_path, frame)
        
        # Construct log entry
        entry = {
            "timestamp": timestamp,
            "match_id": self.match_id,
            "image_path": image_path, # Absolute path for now
            "state": state_info,
            "action": action
        }
        
        # Append to JSONL file
        with open(self.log_file_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")
            
    def new_match(self):
        """Reset match ID for a new game"""
        self.match_id = str(uuid.uuid4())
        self.log_file_path = os.path.join(self.logs_dir, f"{self.match_id}.jsonl")
