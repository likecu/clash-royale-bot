# 状态识别功能实现计划 (State Recognition Implementation Plan)

## 1. 目标
实现对游戏当前界面状态的自动识别，区分：主界面、战斗中、等待中、结束界面、未知状态。

## 2. 核心组件

### 2.1 视觉模块 (`core/vision.py`)
封装 OpenCV 操作，提供图像匹配功能。
- `load_image(path)`: 加载图片 (支持中文路径).
- `find_template(screen, template_name, threshold=0.8)`: 在屏幕截图中寻找指定模板。
    - 输入: 屏幕截图 (numpy array), 模板文件名 (如 `battle_btn.png`).
    - 输出: 匹配中心坐标 (x, y) 或 None.
- `find_color_density(screen, color_range)`: (为战斗逻辑预留) 检测特定颜色像素密度。

### 2.2 状态机 (`core/state_machine.py`)
管理游戏状态。
- `GameState` Enum: `IDLE`, `MATCHING`, `BATTLE`, `END`, `UNKNOWN`.
- `GameStateMachine` Class:
    - `update(frame)`: 传入当前帧，更新状态。
    - 内部维护一组规则: 
        - If "Battle Button" found -> `IDLE`
        - If "Elixir Icon" found -> `BATTLE`
        - If "OK Button" found -> `END`

## 3. 模板资源获取
目前项目中没有模板图片。我将编写一个辅助脚本 `utils/crop_template.py`，用于从 `debug/` 目录下的截图中裁剪出模板。
**对于 MVP 阶段**：
我将先编写代码，然后请您协助（或我自己尝试）从之前的截图 `test_capture.png` 中提取（如果有可用元素），或者请求您提供更多截图（如主界面、战斗界面）。

## 4. 验证计划
1.  **单元测试**: 编写测试脚本，加载一张已知的游戏截图，断言 `vision.find_template` 能找到目标。
2.  **集成测试**: 运行 `main.py`，在控制台实时输出当前识别到的状态 (e.g., "Current State: UNKNOWN")。

## 5. 新增依赖
无 (OpenCV, Numpy 已安装).
