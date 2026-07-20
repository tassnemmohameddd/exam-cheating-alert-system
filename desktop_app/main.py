"""
Entry point for the Exam Cheating Tracking & Alert System

Run with:
    python -m desktop_app.main
or from inside the exam_cheating_alert_system folder:
    python desktop_app/main.py
"""
import os
import sys

# Make sure relative imports (desktop_app.xxx) work when run directly as a script
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from desktop_app.ui.main_window import MainWindow


def main():
    app = MainWindow()
    app.mainloop()


if __name__ == "__main__":
    main()
