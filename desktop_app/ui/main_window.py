"""
Main application window
==========================
Contains:
- An "Upload Video" button to load and process exam footage.
- A live preview of the video while it's being processed (color-coded boxes).
- An instant alert banner when cheating is detected + local screenshot save
  + optional Firebase upload.
- A button to open the Alert History window.
"""
import os
import threading
import tkinter as tk
from tkinter import filedialog, messagebox
from datetime import datetime

import cv2
from PIL import Image, ImageTk

from desktop_app import config
from desktop_app.detector.cheating_detector import CheatingDetector
from desktop_app.services.screenshot_service import ScreenshotService
from desktop_app.services.firebase_service import FirebaseService
from desktop_app.ui.alert_history_window import AlertHistoryWindow


class MainWindow(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(config.APP_TITLE)
        self.geometry("1000x700")

        # Core services
        self.detector = CheatingDetector()
        self.screenshot_service = ScreenshotService()
        self.firebase_service = FirebaseService()

        # Runtime state
        self.video_path = None
        self.is_processing = False
        self.stop_requested = False
        self.all_alerts = []
        # Avoid saving a screenshot for the same student on every single frame -
        # track the last alert time per track ID.
        self._last_alert_time = {}
        self._alert_cooldown_seconds = 5

        self._build_ui()

    # ---------------------------------------------------------------- UI
    def _build_ui(self):
        top_bar = tk.Frame(self, pady=10)
        top_bar.pack(fill="x")

        self.upload_btn = tk.Button(
            top_bar, text="Upload Video", font=("Arial", 12, "bold"),
            bg="#2563eb", fg="white", padx=16, pady=8,
            command=self.on_upload_video,
        )
        self.upload_btn.pack(side="left", padx=10)

        self.stop_btn = tk.Button(
            top_bar, text="Stop", font=("Arial", 11),
            padx=12, pady=8, state="disabled",
            command=self.on_stop_processing,
        )
        self.stop_btn.pack(side="left", padx=5)

        self.history_btn = tk.Button(
            top_bar, text="Alert History", font=("Arial", 11),
            padx=12, pady=8,
            command=self.on_open_history,
        )
        self.history_btn.pack(side="left", padx=5)

        model_status = "Model loaded" if self.detector.model_loaded else "No model found (demo mode)"
        firebase_status = "Firebase connected" if self.firebase_service.enabled else "Firebase offline (local only)"
        self.status_label = tk.Label(
            top_bar, text=f"{model_status}   |   {firebase_status}",
            font=("Arial", 9), fg="gray",
        )
        self.status_label.pack(side="right", padx=10)

        # Video display area
        self.video_label = tk.Label(self, bg="black")
        self.video_label.pack(fill="both", expand=True, padx=10, pady=10)

        # Bottom banner showing the latest alert
        self.alert_banner = tk.Label(
            self, text="Ready - upload an exam video to begin.", font=("Arial", 11),
            bg="#f1f5f9", pady=8,
        )
        self.alert_banner.pack(fill="x", side="bottom")

    # ------------------------------------------------------------ actions
    def on_upload_video(self):
        if self.is_processing:
            return

        path = filedialog.askopenfilename(
            title="Select an exam video",
            filetypes=[("Video files", "*.mp4 *.avi *.mov *.mkv")],
        )
        if not path:
            return

        self.video_path = path
        self.stop_requested = False
        self.is_processing = True
        self.upload_btn.config(state="disabled")
        self.stop_btn.config(state="normal")

        thread = threading.Thread(target=self._process_video, daemon=True)
        thread.start()

    def on_stop_processing(self):
        self.stop_requested = True

    def on_open_history(self):
        AlertHistoryWindow(self, self.all_alerts)

    # -------------------------------------------------------- processing
    def _process_video(self):
        cap = cv2.VideoCapture(self.video_path)
        if not cap.isOpened():
            messagebox.showerror("Error", "Couldn't open this video file.")
            self._reset_processing_state()
            return

        fps = cap.get(cv2.CAP_PROP_FPS) or 25
        delay_ms = int(1000 / fps)

        while cap.isOpened() and not self.stop_requested:
            ret, frame = cap.read()
            if not ret:
                break

            processed_frame, detections = self.detector.process_frame(frame)

            for det in detections:
                if det.is_cheating:
                    self._handle_cheating_event(processed_frame, det)

            self._update_preview(processed_frame)
            cv2.waitKey(max(1, delay_ms // 4))  # doesn't block the UI - runs on a separate thread

        cap.release()
        self._reset_processing_state()

    def _handle_cheating_event(self, frame, detection):
        now = datetime.now()
        last_time = self._last_alert_time.get(detection.track_id)
        if last_time and (now - last_time).total_seconds() < self._alert_cooldown_seconds:
            return  # ignore rapid repeats for the same student

        self._last_alert_time[detection.track_id] = now

        local_path = self.screenshot_service.save(frame, detection.track_id, detection.class_name)
        firebase_url = self.firebase_service.upload_screenshot(local_path)
        alert = self.firebase_service.log_alert(
            track_id=detection.track_id,
            class_name=detection.class_name,
            confidence=detection.confidence,
            local_screenshot_path=local_path,
            firebase_url=firebase_url,
        )
        self.all_alerts.append(alert)

        self.after(0, self._show_alert_banner, detection)

    def _show_alert_banner(self, detection):
        message = (
            f"Cheating alert! Student #{detection.track_id} | "
            f"Behavior: {detection.class_name} | "
            f"Time: {datetime.now().strftime('%I:%M %p')} | "
            f"Screenshot saved."
        )
        self.alert_banner.config(text=message, bg="#fecaca")
        self.after(4000, lambda: self.alert_banner.config(
            text="Processing video...", bg="#f1f5f9",
        ))

    def _update_preview(self, frame):
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        img = Image.fromarray(frame_rgb)

        # Scale down to fit the display area
        display_w = self.video_label.winfo_width() or 900
        display_h = self.video_label.winfo_height() or 550
        img.thumbnail((display_w, display_h))

        photo = ImageTk.PhotoImage(img)

        def update():
            self.video_label.config(image=photo)
            self.video_label.image = photo  # keep a reference

        self.after(0, update)

    def _reset_processing_state(self):
        def reset():
            self.is_processing = False
            self.upload_btn.config(state="normal")
            self.stop_btn.config(state="disabled")
            self.alert_banner.config(text="Processing finished.", bg="#f1f5f9")

        self.after(0, reset)
