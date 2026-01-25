import sys
import math
import tkinter as tk
from tkinter import simpledialog, messagebox

# --- Input Handling ---
def get_grid_dimensions():
    """

    :return:
    """
    root = tk.Tk()
    root.withdraw()
    while True:
        try:
            user_input = simpledialog.askstring("Enter Grid Size", "Format: Rows,Cols\nMinimum: 8,8")
            if user_input is None: sys.exit()
            parts = user_input.split(',')
            rows, cols = int(parts[0].strip()), int(parts[1].strip())
            if rows < 8 or cols < 8:
                messagebox.showerror("Error", "Minimum size is 8x8.")
                continue
            return rows, cols
        except (ValueError, IndexError):
            messagebox.showerror("Error", "Invalid format.")


def get_obstacle_percentage():
    """

    :return:
    """
    root = tk.Tk()
    root.withdraw()
    while True:
        try:
            user_input = simpledialog.askstring("Enter Obstacle Percentage", "Range: 10-20")
            if user_input is None: return None
            pct = float(user_input)
            if 10 <= pct <= 20:
                return math.ceil(pct)
            else:
                messagebox.showerror("Error", "Please enter a value between 10 and 20.")
        except ValueError:
            messagebox.showerror("Error", "Invalid number.")