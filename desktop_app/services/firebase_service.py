"""
Firebase service
==================
Logs every cheating event to Firestore, and optionally uploads the
screenshot to Firebase Storage.

To enable it you need to:
1. Download a Service Account JSON file from the Firebase Console and place
   it at the path set in config.FIREBASE_CREDENTIALS_PATH.
2. Update config.FIREBASE_STORAGE_BUCKET with your own bucket name.
(Full step-by-step walkthrough in firebase_setup_guide.md)

Note: Firebase Storage requires the paid "Blaze" plan. If Storage isn't
available, this service still logs alerts to Firestore normally and simply
skips the cloud upload - screenshots stay saved locally only.

If the credentials file isn't found at all, this class runs in "local-only"
mode without breaking the app - so you can try out the rest of the app even
before Firebase is set up.
"""
import os
from datetime import datetime

from desktop_app import config


class FirebaseService:
    def __init__(self):
        self.enabled = False
        self.db = None
        self.bucket = None
        self._init_firebase()

    def _init_firebase(self):
        if not os.path.exists(config.FIREBASE_CREDENTIALS_PATH):
            print("[Firebase] Credentials file not found - running in local-only mode.")
            return

        try:
            import firebase_admin
            from firebase_admin import credentials, firestore, storage

            if not firebase_admin._apps:
                cred = credentials.Certificate(config.FIREBASE_CREDENTIALS_PATH)
                firebase_admin.initialize_app(cred, {
                    "storageBucket": config.FIREBASE_STORAGE_BUCKET,
                })

            self.db = firestore.client()
            self.enabled = True
            print("[Firebase] Connected successfully (Firestore).")

            try:
                self.bucket = storage.bucket()
            except Exception:
                self.bucket = None
                print("[Firebase] Storage isn't available (requires the Blaze plan) - skipping cloud image upload.")
        except Exception as e:
            print(f"[Firebase] Connection failed: {e}")

    def upload_screenshot(self, local_path: str) -> str:
        """Uploads an image to Firebase Storage and returns its public URL.
        Returns '' if Firebase or Storage isn't available."""
        if not self.enabled or not self.bucket:
            return ""
        try:
            filename = os.path.basename(local_path)
            blob = self.bucket.blob(f"screenshots/{filename}")
            blob.upload_from_filename(local_path)
            blob.make_public()
            return blob.public_url
        except Exception as e:
            print(f"[Firebase] Failed to upload screenshot: {e}")
            return ""

    def log_alert(self, track_id: int, class_name: str, confidence: float,
                   local_screenshot_path: str, firebase_url: str = "") -> dict:
        """
        Logs a cheating event to Firestore (if enabled) and returns the
        event dict so it can also be displayed in the alert history window
        even when Firebase is offline.
        """
        alert_data = {
            "track_id": track_id,
            "behavior": class_name,
            "confidence": round(confidence, 3),
            "timestamp": datetime.now().isoformat(),
            "screenshot_path": local_screenshot_path,
            "screenshot_url": firebase_url,
        }

        if self.enabled:
            try:
                self.db.collection(config.FIRESTORE_ALERTS_COLLECTION).add(alert_data)
            except Exception as e:
                print(f"[Firebase] Failed to log event to Firestore: {e}")

        return alert_data

    def get_all_alerts(self) -> list:
        """Returns every event stored in Firestore (to display in alert history)."""
        if not self.enabled:
            return []
        try:
            docs = (
                self.db.collection(config.FIRESTORE_ALERTS_COLLECTION)
                .order_by("timestamp", direction="DESCENDING")
                .stream()
            )
            return [doc.to_dict() for doc in docs]
        except Exception as e:
            print(f"[Firebase] Failed to read events: {e}")
            return []
