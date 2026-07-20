# Exam Cheating Tracking & Alert System

A Python desktop application that monitors exam-hall video, detects suspicious
cheating behavior (phone use, looking around, etc.), tracks each student
across frames, and raises real-time alerts — with optional cloud logging via
Firebase.

The app draws a color-coded bounding box around every tracked person
(🟥 red = cheating behavior detected, 🟩 green = normal), captures a
screenshot the moment an alert triggers, and keeps a searchable history of
every event.

## ✨ Features

- Real-time detection of cheating behaviors using a custom-trained YOLOv8 model
- Multi-person tracking with ByteTrack, so each student keeps a consistent ID across the video
- Color-coded live preview — red boxes for flagged behavior, green for normal behavior
- Automatic local screenshots saved the moment a cheating event is detected
- Alert history window to review past events and their screenshots
- Optional Firebase integration (Firestore) to log alerts to the cloud — the app runs perfectly well in local-only mode if Firebase isn't configured

## 📁 Project Structure

```
exam_cheating_alert_system/
├── model_training/                 # YOLO model training (run on Kaggle/Colab with GPU)
│   ├── train_yolo_kaggle.py        # Training script (download dataset + train + export model)
│   └── README_TRAINING.md          # Step-by-step training instructions
│
├── desktop_app/                    # The desktop application (Tkinter)
│   ├── main.py                     # Application entry point
│   ├── config.py                   # Project settings (paths, confidence threshold, etc.)
│   ├── detector/
│   │   └── cheating_detector.py    # Detection + tracking (YOLO + ByteTrack)
│   ├── services/
│   │   ├── firebase_service.py     # Logs events to Firestore, optionally uploads screenshots
│   │   └── screenshot_service.py   # Saves screenshots locally
│   ├── ui/
│   │   ├── main_window.py          # Main screen (video upload + live preview)
│   │   └── alert_history_window.py # Alert history screen + screenshot viewer
│   ├── models/                     # Trained model (best.pt) goes here
│   └── alerts/screenshots/         # Local screenshot storage
│
├── firebase_setup_guide.md         # How to set up Firebase (Firestore + Storage)
├── how_to_run_project.txt          # Quick step-by-step run instructions
└── requirements.txt
```

## 🧠 How it works

1. **Detection & tracking** — Each video frame is passed through a YOLOv8
   model fine-tuned on an exam-cheating dataset (classes: `Looking around`,
   `No cheating`, `Phone use`). Ultralytics' built-in ByteTrack tracker keeps
   a consistent ID per student across frames.
2. **Alerting** — Whenever a tracked student is classified with a
   non-"normal" behavior, the app draws a red box, saves a screenshot, and
   logs the event (locally, and to Firestore if configured). A 5-second
   cooldown per student prevents duplicate alerts from consecutive frames.
3. **Review** — The Alert History window lists every logged event and lets
   you double-click to view its screenshot.

## ⚙️ Setup

```bash
cd exam_cheating_alert_system
python -m venv venv
venv\Scripts\activate        # Windows
pip install -r requirements.txt
```

See `how_to_run_project.txt` for the full step-by-step guide.

## ▶️ Running the app

```bash
python desktop_app/main.py
```

> Note: the app runs fine without a trained model, but detection will be
> disabled until you place `best.pt` inside `desktop_app/models/`
> (see `model_training/README_TRAINING.md`).

## 🗂️ Dataset

Model trained on the **Exam Cheating** dataset from Roboflow Universe
(v12, 3799 images): classes `Looking around`, `No cheating`, `Phone use`.

https://universe.roboflow.com/trn-quang-tip/exam-cheating-9iz1y-rrfsz

Trained with YOLOv8s for 60 epochs — final results: **mAP50 = 0.68**,
mAP50-95 = 0.37.

## 🔒 Firebase & credentials

This project uses Firebase Firestore (and optionally Storage) for cloud
logging. See `firebase_setup_guide.md` for the full setup. Your own
`firebase_service_account.json` is never committed to this repository —
each user must generate and provide their own.
