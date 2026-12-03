import sys
import math
import tkinter as tk
from tkinter import simpledialog, messagebox

# --- Input Handling ---
def get_grid_dimensions():
    """
    This function creates the pop-up that asks the user to enter the grid size.

    There is a constraint to only allow matrices with order >= 8x8.

    :return: rows, cols (returns a comma separated list of two integers - the first: row and the second: column respectively).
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
    This function creates the pop-up that asks the user to enter the obstacle percentage.

    The constraint allows the input to only be between 10 and 20.
    *The user can input a decimal value!

    :return: the percentage of the obstacles as float (value rounded to the upper bound).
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