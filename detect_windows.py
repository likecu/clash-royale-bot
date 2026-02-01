import Quartz

def list_windows():
    # kCGWindowListOptionOnScreenOnly = 1
    # kCGNullWindowID = 0
    windows = Quartz.CGWindowListCopyWindowInfo(
        Quartz.kCGWindowListOptionOnScreenOnly,
        0
    )
    
    for w in windows:
        owner = w.get('kCGWindowOwnerName', '')
        title = w.get('kCGWindowName', '')
        if 'WeChat' in owner or '微信' in owner:
            print(f"ID: {w.get('kCGWindowNumber')}, Owner: {owner}, Title: {title}, Bounds: {w.get('kCGWindowBounds')}")

if __name__ == "__main__":
    list_windows()
