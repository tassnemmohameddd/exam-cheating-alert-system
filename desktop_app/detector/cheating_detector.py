"""
Cheating detection + tracking
================================
Uses YOLO (ultralytics) with its built-in tracker (ByteTrack) to:
1. Detect every student in the frame.
2. Assign each one a stable ID across frames (tracking).
3. Flag whether their behavior is "cheating" or "normal", based on the class
   the model predicted.

If the trained model (best.pt) isn't available yet, this class safely falls
back to returning the raw frame with no detections, so the rest of the app
still runs.
"""
import os
from dataclasses import dataclass
from typing import List

import cv2

from desktop_app import config


@dataclass
class Detection:
    track_id: int
    class_name: str
    confidence: float
    box: tuple  # (x1, y1, x2, y2)
    is_cheating: bool


class CheatingDetector:
    def __init__(self, model_path: str = None, confidence: float = None):
        self.model_path = model_path or config.MODEL_PATH
        self.confidence = confidence or config.CONFIDENCE_THRESHOLD
        self.model = None
        self.model_loaded = False
        self._load_model()

    def _load_model(self):
        if not os.path.exists(self.model_path):
            print(f"[Warning] Model not found at: {self.model_path}")
            print("Place best.pt there (see model_training/README_TRAINING.md)")
            return
        try:
            from ultralytics import YOLO
            self.model = YOLO(self.model_path)
            self.model_loaded = True
            print(f"Model loaded successfully: {self.model_path}")
        except Exception as e:
            print(f"[Error] Failed to load model: {e}")

    def process_frame(self, frame):
        """
        Takes a frame (OpenCV numpy array) and returns:
        - the frame with bounding boxes drawn on it
        - a list of all detections (Detection) found in this frame
        """
        detections: List[Detection] = []

        if not self.model_loaded:
            # No model yet - return the frame unchanged
            return frame, detections

        results = self.model.track(
            frame,
            conf=self.confidence,
            tracker=config.TRACKER_CONFIG,
            persist=True,
            verbose=False,
        )

        result = results[0]
        if result.boxes is None or result.boxes.id is None:
            return frame, detections

        boxes = result.boxes.xyxy.cpu().numpy()
        track_ids = result.boxes.id.cpu().numpy().astype(int)
        confidences = result.boxes.conf.cpu().numpy()
        class_ids = result.boxes.cls.cpu().numpy().astype(int)
        class_names_map = result.names

        for box, track_id, conf, class_id in zip(boxes, track_ids, confidences, class_ids):
            x1, y1, x2, y2 = map(int, box)
            class_name = class_names_map.get(class_id, str(class_id))
            is_cheating = class_name not in config.NORMAL_CLASS_NAMES

            det = Detection(
                track_id=int(track_id),
                class_name=class_name,
                confidence=float(conf),
                box=(x1, y1, x2, y2),
                is_cheating=is_cheating,
            )
            detections.append(det)

            color = config.COLOR_CHEATING if is_cheating else config.COLOR_NORMAL
            label = f"ID {track_id} | {class_name} {conf:.2f}"

            cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
            cv2.rectangle(frame, (x1, y1 - 22), (x1 + max(150, len(label) * 8), y1), color, -1)
            cv2.putText(
                frame, label, (x1 + 4, y1 - 6),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1, cv2.LINE_AA,
            )

        return frame, detections
