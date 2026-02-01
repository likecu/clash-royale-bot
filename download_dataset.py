from roboflow import Roboflow
import os

# Create datasets directory if it doesn't exist
os.makedirs("datasets", exist_ok=True)
os.chdir("datasets")

rf = Roboflow(api_key="7ls4pwUUVOnkUFeYRYZ0")
project = rf.workspace("angelfire").project("clash-royale-cylln")
version = project.version(6)
dataset = version.download("yolov8")

print("Download complete!")
