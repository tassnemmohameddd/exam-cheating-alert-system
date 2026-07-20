"""
Local screenshot service - saves captured frames into alerts/screenshots
"""
import os
from datetime import datetime

import cv2

from desktop_app import config


class ScreenshotService:
    def __init__(self, folder: str = None):
        self.folder = folder or config.SCREENSHOTS_DIR
        os.makedirs(self.folder, exist_ok=True)

    def save(self, frame, track_id: int, class_name: str) -> str:
        """
        Saves the frame as an image and returns its full local path.
        The filename includes a timestamp, the student's track ID, and the
        detected behavior, so it's easy to match up with the alert log.
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")[:-3]
        safe_class_name = class_name.replace(" ", "_")
        filename = f"{timestamp}_id{track_id}_{safe_class_name}.jpg"
        filepath = os.path.join(self.folder, filename)

        cv2.imwrite(filepath, frame)
        return filepath
