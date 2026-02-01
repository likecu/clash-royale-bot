# 皇室战争自动化 (Clash Royale Bot)

本项目旨在 macOS 环境下，通过 OpenCV 和机器学习 (YOLOv8) 实现《皇室战争》微信小程序的自动化对战。

## 项目架构

### 1. 核心模块 (Core)
- **State Machine (`core/state_machine.py`)**: 管理游戏状态（主界面、匹配中、战斗中、结束）。
- **Agent (`core/agent.py`)**: 执行决策逻辑。目前侧重于战斗阶段，基于感知到的状态（圣水、卡牌）进行下兵。
- **Vision (`core/vision.py`)**: (计划中) 负责图像处理，包括模板匹配和 YOLO 推理的前处理。

### 2. 视觉识别 (Perception)
- **Traditional CV**: 使用 OpenCV 模板匹配识别固定 UI（如按钮、图标）。
- **Deep Learning**: 引入 YOLOv8 模型 (`ultralytics`) 用于复杂场景下的单位识别和状态判断。
  - 数据集: 来源于 Roboflow，包含游戏内各种元素。
  - 训练: 使用 `train_model.py` 在本地进行训练（支持 MPS 加速）。

### 3. 操作执行 (Action)
- **Input**: 使用 `PyAutoGUI` 模拟鼠标点击。
- **Coordinates**: 采用相对坐标系 (0.0 - 1.0)，适配不同窗口大小。配置文件在 `utils/config.py`。
- **Window Management**: 使用 `detect_windows.py` (Quartz) 精确获取微信小程序窗口位置。

### 4. 目录结构
- `datasets/`: 存放训练数据 (Git ignored)。
- `runs/`: 存放模型训练日志和权重 (Git ignored)。
- `utils/`: 包含配置、模板裁剪等辅助脚本。
- `README_WINDOWS.md`: Windows 环境下的训练/运行指南。

## 快速开始

### macOS
1. 安装依赖: `pip install -r requirements.txt`
2. 运行主程序: `python main.py`

### Windows (进行模型训练)
请参考 [README_WINDOWS.md](README_WINDOWS.md) 进行环境配置和模型训练。
