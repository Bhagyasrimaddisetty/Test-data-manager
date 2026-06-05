"""
Test Data Manager — Entry Point
Run: python main.py
"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

import tkinter as tk
from src.app import TestDataManagerApp

if __name__ == "__main__":
    root = tk.Tk()
    app = TestDataManagerApp(root)
    root.mainloop()
