from ultralytics import YOLO
import glob
import os
import cv2

def main():
    # Load the best model
    base_dir = "runs/detect"
    # Find the latest train folder
    train_dirs = glob.glob(os.path.join(base_dir, "train*"))
    if not train_dirs:
        print("No training run found.")
        return
    
    # Sort by modification time to find the most recent run
    latest_train_dir = max(train_dirs, key=os.path.getmtime)
    print(f"Using latest training directory: {latest_train_dir}")
    
    model_path = os.path.join(latest_train_dir, "weights/best.pt")
    if not os.path.exists(model_path):
        print(f"Model not found at {model_path}, trying last.pt")
        model_path = os.path.join(latest_train_dir, "weights/last.pt")
        
    if not os.path.exists(model_path):
         print("No weights found (yet). Training might still be in progress or failed.")
         return

    model = YOLO(model_path)

    # Run inference on 'test' images
    test_images = glob.glob("datasets/Clash-royale-6/test/images/*.jpg")
    if not test_images:
         test_images = glob.glob("datasets/Clash-royale-6/test/images/*.png")
    
    if test_images:
        # Test on the first image found
        img_path = test_images[0]
        print(f"Testing on {img_path}")
        results = model(img_path)  # return a list of Results objects
        
        # Process results list
        for result in results:
            output_filename = "inference_result.jpg"
            result.save(filename=output_filename)  # save to disk
            print(f"Result saved to {output_filename}")
            
            # Print detected classes
            if hasattr(result, 'boxes'):
                for box in result.boxes:
                    cls_id = int(box.cls[0])
                    conf = float(box.conf[0])
                    name = result.names[cls_id]
                    print(f"Detected: {name} ({conf:.2f})")
    else:
        print("No test images found.")

if __name__ == '__main__':
    main()
