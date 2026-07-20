# Training the Cheating Detection Model (on Kaggle)

## 1. Set up a Roboflow account
1. Sign up for a free account at https://roboflow.com
2. Open the recommended dataset:
   https://universe.roboflow.com/trn-quang-tip/exam-cheating-9iz1y-rrfsz
3. Click **Download Dataset** -> choose **YOLOv8** format -> **show download code**.
   This gives you the exact `workspace()`, `project()`, `version()` values
   (may differ slightly from the ones in the script if a newer version is released).
4. Grab your **API Key** from https://app.roboflow.com/settings/api

## 2. Set up a Kaggle Notebook
1. Kaggle -> Create -> New Notebook
2. On the right: **Settings -> Accelerator -> GPU T4 x2**
3. **Add-ons -> Secrets** -> add a secret named `ROBOFLOW_API_KEY` with your API key
4. Paste the contents of `train_yolo_kaggle.py` into a cell, and above it add a cell with:
   ```
   !pip install ultralytics roboflow -q
   ```

## 3. Run the training
- Training takes some time (~3800 images, expect 30-60 minutes for 60 epochs on a T4).
- You can lower `epochs` to 30 first if you want a quick trial run.

## 4. Merging more datasets (optional - advanced step)
If you want to add classes like "passing paper" or "cheat sheet", you can merge
another dataset (e.g. `online-exam-cheating-detection-kvdul/cheating-faalb-jvigx-jxt99`)
using Roboflow's "Merge datasets" feature or by combining the files manually.
This isn't required right away - start with one dataset and see the results first.

## 5. Download the model
After training finishes, look in the Output panel next to the notebook for:
`runs/detect/train/weights/best.pt`

Download it and place it here exactly:
```
desktop_app/models/best.pt
```

The desktop app automatically reads the model from that path.
