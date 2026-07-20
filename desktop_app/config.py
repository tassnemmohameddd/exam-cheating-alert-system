"""
Project configuration - every adjustable path and value lives here in one place.
"""
import os

# ---------- Base paths ----------
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # exam_cheating_alert_system/

MODEL_PATH = os.path.join(BASE_DIR, "desktop_app", "models", "best.pt")

SCREENSHOTS_DIR = os.path.join(BASE_DIR, "desktop_app", "alerts", "screenshots")
os.makedirs(SCREENSHOTS_DIR, exist_ok=True)

# ---------- Detection settings ----------
CONFIDENCE_THRESHOLD = 0.45        # minimum confidence to accept a detection
TRACKER_CONFIG = "bytetrack.yaml"  # ByteTrack, bundled with ultralytics

# Class names considered "normal" (not cheating) - must match the class names
# in data.yaml. After training, open data.yaml and update this set if the
# class names differ.
NORMAL_CLASS_NAMES = {"No cheating", "not-cheating", "normal"}

# ---------- Bounding box colors (BGR for OpenCV) ----------
COLOR_CHEATING = (0, 0, 255)     # red
COLOR_NORMAL = (0, 200, 0)       # green

# ---------- Firebase ----------
# Path to the Service Account file you download from the Firebase Console
# (full walkthrough in firebase_setup_guide.md)
FIREBASE_CREDENTIALS_PATH = os.path.join(BASE_DIR, "firebase_service_account.json")
FIREBASE_STORAGE_BUCKET = "exam-cheating-system.appspot.com"  # update from Firebase Console

# Firestore collection name where every alert event is stored
FIRESTORE_ALERTS_COLLECTION = "cheating_alerts"

# ---------- App ----------
APP_TITLE = "Exam Cheating Tracking & Alert System"
APP_ICON_PATH = os.path.join(BASE_DIR, "desktop_app", "assets", "icon.ico")  # optional
