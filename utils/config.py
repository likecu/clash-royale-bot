import os

# 路径配置
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS_DIR = os.path.join(PROJECT_ROOT, "assets")
TEMPLATES_DIR = os.path.join(ASSETS_DIR, "templates")
DEBUG_DIR = os.path.join(ASSETS_DIR, "debug")
DATA_DIR = os.path.join(PROJECT_ROOT, "data") # Data collection directory

# OCR 工具配置
GEMINI_OCR_SCRIPT = "/Volumes/600g/app1/doubao获取/python/gemini_ocr.py"
OCR_PYTHON_EXECUTABLE = "/Users/aaa/python-sdk/python3.13.2/bin/python" # 用于运行 OCR 的解释器 (如果与主环境不同)

# 游戏窗口配置
WINDOW_OWNER = "微信"
WINDOW_TITLE_KEYWORDS = ["WeChat", "微信", "小程序"]  # 需根据实际窗口微调

# 战斗配置
DEFAULT_CARD_PLAY_DELAY = 1.0 # 下牌间隔
DRY_RUN = False # 如果为 True，只打印不实际点击

# 战斗坐标配置 (相对坐标 0.0 - 1.0)
# 基于 1080x1920 计算: 150/1080=0.139, 1650/1920=0.859
# 卡槽位置 (4张卡牌的中心点)
# 卡槽位置 (4张卡牌的中心点)
# 修正记录: 原坐标偏左导致点第4张卡实际点到第3张。
# 整体右移一个卡位 (约 0.157 宽度)
# 新坐标估算: Slot N = Old Slot (N+1)
CARD_SLOTS = [
    (0.296, 0.859), # 卡牌 1
    (0.454, 0.859), # 卡牌 2
    (0.611, 0.859), # 卡牌 3
    (0.768, 0.859)  # 卡牌 4
]

# 部署位置 (相对坐标)
# 左桥: 200/1080=0.185, 950/1920=0.495
# 右桥: 880/1080=0.815
DEPLOY_POSITIONS = {
    "bridge_left": (0.185, 0.495),
    "bridge_right": (0.815, 0.495),
    "center_defense": (0.500, 0.625),
    "king_tower": (0.500, 0.729),
    "king_tower_front": (0.500, 0.700)
}
