"""
Cheating detection model training script (YOLOv8)
=====================================================
This is meant to run in a Kaggle Notebook (GPU T4), not on a local machine.

Steps:
1. Open Kaggle -> Create Notebook.
2. Notebook Settings -> Accelerator -> GPU T4 x2.
3. Add-ons -> Secrets: add a secret named ROBOFLOW_API_KEY with your API key
   (find it at https://app.roboflow.com -> Settings -> API Keys).
4. Paste this code into a cell and run it.
5. Once finished, the best model will be here: runs/detect/train/weights/best.pt
   Download it and place it at: desktop_app/models/best.pt
"""

import os

# ---------- 1) Install dependencies (first cell in Kaggle) ----------
# !pip install ultralytics roboflow -q

from roboflow import Roboflow
from ultralytics import YOLO

# ---------- 2) Download the dataset from Roboflow ----------
try:
    from kaggle_secrets import UserSecretsClient
    ROBOFLOW_API_KEY = UserSecretsClient().get_secret("ROBOFLOW_API_KEY")
except Exception:
    # If running locally or in Colab, set the API key here or as an env var
    ROBOFLOW_API_KEY = os.environ.get("ROBOFLOW_API_KEY", "PUT_YOUR_ROBOFLOW_API_KEY_HERE")

rf = Roboflow(api_key=ROBOFLOW_API_KEY)

# Recommended dataset: Exam Cheating (Looking around / No cheating / Phone use)
# To use a different dataset, open it on Roboflow and click "Download Dataset"
# -> choose YOLOv8 format -> it will give you the exact workspace/project/version
project = rf.workspace("trn-quang-tip").project("exam-cheating-9iz1y-rrfsz")
dataset = project.version(12).download("yolov8")  # v12 - 3799 images (latest available)

DATA_YAML = os.path.join(dataset.location, "data.yaml")

# ---------- 3) Training ----------
# Start from a YOLOv8 small model pretrained on COCO (transfer learning)
model = YOLO("yolov8s.pt")

results = model.train(
    data=DATA_YAML,
    epochs=60,
    imgsz=640,
    batch=16,
    patience=15,          # early stopping if there's no improvement
    project="runs/detect",
    name="train",
    exist_ok=True,
)

# ---------- 4) Evaluate the model ----------
metrics = model.val()
print("mAP50:", metrics.box.map50)
print("mAP50-95:", metrics.box.map)

# ---------- 5) Export the best model ----------
best_model_path = "runs/detect/train/weights/best.pt"
print(f"\nBest model saved at: {best_model_path}")
print("Download it (Kaggle: from the Output panel) and place it at desktop_app/models/best.pt")

# ---------- (optional) quick test on an image ----------
# test_results = model.predict("path/to/test_image.jpg", save=True, conf=0.4)
