import Quartz
import cv2
import numpy as np

def test():
    # Try to find WeChat window again
    options = Quartz.kCGWindowListOptionOnScreenOnly
    window_list = Quartz.CGWindowListCopyWindowInfo(options, Quartz.kCGNullWindowID)
    
    wid = None
    for w in window_list:
        if '微信' in w.get('kCGWindowOwnerName', ''):
             bounds = w.get('kCGWindowBounds', {})
             if bounds.get('Width', 0) < 500 and bounds.get('Width', 0) > 100:
                 wid = w.get('kCGWindowNumber')
                 print(f"Targeting ID: {wid}")
                 break
    
    if wid is None:
        print("No window found.")
        return

    print("Attempting capture...")
    image_ref = Quartz.CGWindowListCreateImage(
        Quartz.CGRectNull,
        Quartz.kCGWindowListOptionIncludingWindow,
        wid,
        Quartz.kCGWindowImageBoundsIgnoreFraming
    )
    
    if image_ref:
        print("Capture SUCCESS!")
    else:
        print("Capture FAILED (returned None)")

if __name__ == "__main__":
    test()
