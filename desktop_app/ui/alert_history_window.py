"""
Alert History window + screenshot viewer
"""
import os
import tkinter as tk
from tkinter import ttk

from PIL import Image, ImageTk


class AlertHistoryWindow(tk.Toplevel):
    def __init__(self, parent, alerts: list):
        super().__init__(parent)
        self.title("Alert History")
        self.geometry("780x480")
        self.alerts = alerts

        self._build_table()
        self._populate_table()

    def _build_table(self):
        columns = ("timestamp", "track_id", "behavior", "confidence", "screenshot")
        headings = {
            "timestamp": "Time",
            "track_id": "Student ID",
            "behavior": "Behavior",
            "confidence": "Confidence",
            "screenshot": "Screenshot",
        }

        self.tree = ttk.Treeview(self, columns=columns, show="headings", height=15)
        for col in columns:
            self.tree.heading(col, text=headings[col])
            self.tree.column(col, width=140, anchor="center")

        self.tree.pack(fill="both", expand=True, padx=10, pady=10)
        self.tree.bind("<Double-1>", self._on_row_double_click)

        tk.Label(
            self, text="Double-click any row to open its screenshot",
            fg="gray",
        ).pack(pady=(0, 8))

    def _populate_table(self):
        # Most recent first
        for alert in reversed(self.alerts):
            self.tree.insert("", "end", values=(
                alert.get("timestamp", ""),
                alert.get("track_id", ""),
                alert.get("behavior", ""),
                alert.get("confidence", ""),
                os.path.basename(alert.get("screenshot_path", "")),
            ))

    def _on_row_double_click(self, event):
        selected = self.tree.selection()
        if not selected:
            return
        item = self.tree.item(selected[0])
        index = self.tree.index(selected[0])
        alert = list(reversed(self.alerts))[index]
        path = alert.get("screenshot_path", "")
        if path and os.path.exists(path):
            self._show_screenshot(path)

    def _show_screenshot(self, path: str):
        viewer = tk.Toplevel(self)
        viewer.title(os.path.basename(path))

        img = Image.open(path)
        img.thumbnail((700, 700))
        photo = ImageTk.PhotoImage(img)

        label = tk.Label(viewer, image=photo)
        label.image = photo  # keep a reference so the image isn't garbage-collected
        label.pack(padx=10, pady=10)
