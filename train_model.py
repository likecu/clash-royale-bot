from ultralytics import YOLO
import os

if __name__ == '__main__':
    # Load a model
    model = YOLO("yolov8n.pt")  # load a pretrained model

    # Use absolute path
    data_path = os.path.abspath("datasets/Clash-royale-6/data.yaml")
    
    print(f"Starting training on {data_path}...")

    # Train
    # device='mps' for Mac acceleration
    # We use a smaller epoch count for the first run to ensure it works, 
    # but 50 is enough to get some results.
    try:
        model.train(data=data_path, epochs=50, imgsz=640, device='mps', plots=True)
    except Exception as e:
        print(f"MPS training failed or not available, falling back to CPU. Error: {e}")
        model.train(data=data_path, epochs=50, imgsz=640, device='cpu', plots=True)
