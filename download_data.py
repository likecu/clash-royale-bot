from roboflow import Roboflow

# 初始化 (API Key 在你的 Roboflow Settings -> Workspaces 里找)
# 请替换下面的 "你的API_KEY" 为真实的 API Key
rf = Roboflow(api_key="你的API_KEY") 
project = rf.workspace("你的工作区名称").project("clash-royale-detection-xxxx") # 请替换为实际的项目信息
dataset = project.version(6).download("yolov8")
