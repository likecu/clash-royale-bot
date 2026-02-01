from ultralytics import YOLO
import os

# Define dataset location
# You will need to export your dataset from Roboflow in YOLOv8 format
# and unzip it to this directory.
dataset_yaml = "data/clash_royale_dataset/data.yaml"

def train_yolo():
    # Load a model
    model = YOLO("yolov8n.pt")  # load a pretrained model (recommended for training)

    # Train the model
    results = model.train(
        data=dataset_yaml, 
        epochs=100, 
        imgsz=640, 
        device="cpu", # Change to "mps" for Mac M1/M2/M3 acceleration if available, or "cuda" for Windows
        project="clash_royale_yolo",
        name="yolov8n_v1"
    )
    
    # Export the model
    model.export(format="onnx")

if __name__ == "__main__":
    if not os.path.exists(dataset_yaml):
        print(f"Dataset configuration not found at {dataset_yaml}")
        print("Please download the dataset from Roboflow and place it in data/clash_royale_dataset/")
    else:
        train_yolo()
