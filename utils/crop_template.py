import cv2
import sys
import os
import argparse

# 确保能导入 config
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils import config

drawing = False
ix, iy = -1, -1
rect_end_x, rect_end_y = -1, -1

def draw_rect(event, x, y, flags, param):
    global ix, iy, drawing, rect_end_x, rect_end_y
    
    if event == cv2.EVENT_LBUTTONDOWN:
        drawing = True
        ix, iy = x, y
        rect_end_x, rect_end_y = x, y

    elif event == cv2.EVENT_MOUSEMOVE:
        if drawing:
            rect_end_x, rect_end_y = x, y

    elif event == cv2.EVENT_LBUTTONUP:
        drawing = False
        rect_end_x, rect_end_y = x, y
        print(f"Selected Region: ({min(ix,x)}, {min(iy,y)}) -> ({max(ix,x)}, {max(iy,y)})")

def main():
    global ix, iy, rect_end_x, rect_end_y
    
    parser = argparse.ArgumentParser(description="Crop templates from an image.")
    parser.add_argument("image_path", nargs="?", default=os.path.join(config.DEBUG_DIR, "test_capture.png"), help="Path to the source image")
    args = parser.parse_args()

    img_path = args.image_path
    if not os.path.exists(img_path):
        print(f"Error: Image not found at {img_path}")
        return

    img = cv2.imread(img_path)
    if img is None:
        print("Error: Could not load image.")
        return

    clone = img.copy()
    cv2.namedWindow("Crop Template")
    cv2.setMouseCallback("Crop Template", draw_rect)

    print("Instructions:")
    print("1. Drag mouse to select an area.")
    print("2. Press 's' to save the selected area.")
    print("3. Press 'r' to reset selection.")
    print("4. Press 'q' to quit.")

    while True:
        display_img = clone.copy()
        
        # Draw rectangle if selecting
        if ix != -1 and rect_end_x != -1:
            cv2.rectangle(display_img, (ix, iy), (rect_end_x, rect_end_y), (0, 255, 0), 2)

        cv2.imshow("Crop Template", display_img)
        key = cv2.waitKey(1) & 0xFF

        if key == ord("r"):
            clone = img.copy()
            ix, iy = -1, -1
            rect_end_x, rect_end_y = -1, -1
            print("Reset.")

        elif key == ord("s"):
            if ix != -1 and rect_end_x != -1:
                # Calculate coordinates
                x1, y1 = min(ix, rect_end_x), min(iy, rect_end_y)
                x2, y2 = max(ix, rect_end_x), max(iy, rect_end_y)
                
                if x2 - x1 > 0 and y2 - y1 > 0:
                    roi = img[y1:y2, x1:x2]
                    
                    template_name = input("Enter template name (e.g., battle_btn): ").strip()
                    if template_name:
                        if not template_name.endswith(".png"):
                            template_name += ".png"
                        
                        save_path = os.path.join(config.TEMPLATES_DIR, template_name)
                        if not os.path.exists(config.TEMPLATES_DIR):
                            os.makedirs(config.TEMPLATES_DIR)
                            
                        cv2.imwrite(save_path, roi)
                        print(f"Saved template to: {save_path}")
                    else:
                        print("Save cancelled.")
                else:
                    print("Invalid selection size.")
            else:
                print("No region selected to save.")

        elif key == ord("q"):
            break

    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
