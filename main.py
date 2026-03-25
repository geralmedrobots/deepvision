"""
BioVision – Entry Point
=======================
Run this file to start the application:

    python main.py

The old ``fullapp.py`` is kept as a reference / backup.
"""

import tkinter as tk
from biovision.controller import AppController


def main() -> None:
    root = tk.Tk()
    AppController(root)
    root.mainloop()


if __name__ == "__main__":
    main()
