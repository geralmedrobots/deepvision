"""
CameraScene
===========
Builds and manages all widgets that belong to the live-camera view:
  • Full-screen preview canvas
  • PU / ID entry widgets
  • Capture / Exit / Comment / Distance buttons
"""

import tkinter as tk
from tkinter import ttk


class CameraScene:
    """Owns every widget shown during the live-camera preview."""

    def __init__(self, window: tk.Tk, controller) -> None:
        """
        Parameters
        ----------
        window      Root Tk window.
        controller  AppController instance (used for button callbacks).
        """
        self._window = window
        self._ctrl = controller
        self._build()

    # ------------------------------------------------------------------
    # Build
    # ------------------------------------------------------------------

    def _build(self) -> None:
        ctrl = self._ctrl
        win = self._window

        # ---- Preview canvas ----
        self.camera_canvas = tk.Canvas(win, width=2560, height=1440)

        # ---- PU / ID frame ----
        self.pu_id_frame = tk.Frame(win)

        self.pu_label = tk.Label(self.pu_id_frame, text="PU")
        self.pu_entry = tk.Entry(self.pu_id_frame, width=10)
        self.pu_entry.bind("<Button-1>", ctrl.pop_up_keyboard)

        self.pu_stringvar = tk.StringVar()
        self.pu_button = tk.Button(
            self.pu_id_frame,
            textvariable=self.pu_stringvar,
            command=ctrl.count_pu,
            width=6,
        )

        self.id_label = tk.Label(self.pu_id_frame, text="ID")
        self.id_stringvar = tk.StringVar()
        self.id_combobox = ttk.Combobox(
            self.pu_id_frame,
            textvariable=self.id_stringvar,
            state="normal",
            values=[],
            width=10,
        )
        self.id_combobox.bind("<Button-1>", ctrl.pop_up_keyboard)
        self.id_button = tk.Button(
            self.pu_id_frame, text="IDs", width=6, command=ctrl.set_ids
        )

        # ---- Action buttons ----
        self.capturar_button = tk.Button(
            win,
            text="Capturar",
            command=ctrl.take_photo,
            width=10,
            height=2,
            font=("Segoe UI", 12, "bold"),
            bg="#8fd19e",
        )
        self.sair_button = tk.Button(
            win,
            text="Sair",
            command=win.destroy,
            bg="#d9534f",
            fg="white",
            width=10,
            height=2,
            font=("Segoe UI", 12, "bold"),
        )
        self.comentario_button = tk.Button(
            win,
            text="Comentário",
            command=ctrl.regen_comentar,
            width=10,
            height=2,
            font=("Segoe UI", 12, "bold"),
        )
        self.ignore_distance_button = tk.Button(
            win,
            text="Ignorar Distância",
            command=ctrl.toggle_distance,
            width=10,
            height=2,
            font=("Segoe UI", 12, "bold"),
        )

        # ---- Distance label ----
        self.distancia_stringvar = tk.StringVar()
        self.distancia_label = tk.Label(win, textvariable=self.distancia_stringvar)

    # ------------------------------------------------------------------
    # Show / Hide
    # ------------------------------------------------------------------

    def show(self) -> None:
        """Place all camera-scene widgets on screen."""
        self.pu_id_frame.grid(row=0, column=1)
        self.pu_entry.config(state="normal")
        self.pu_entry.delete(0, tk.END)

        self.pu_label.grid(row=0, column=1, sticky="e", padx=5, pady=2)
        self.pu_entry.grid(row=0, column=2, sticky="ew", padx=5, pady=2)
        self.pu_button.grid(row=1, column=3, sticky="w", padx=5, pady=2)
        self.pu_stringvar.set("Contar")

        self.id_label.grid(row=1, column=1, sticky="ne", padx=5, pady=2)
        self.id_combobox.grid(row=1, column=2, sticky="new", padx=5, pady=2)
        self.id_button.grid(row=0, column=3, sticky="nw", padx=5, pady=2)
        self.id_combobox.config(values=[])
        self.id_combobox.set("")

        self.camera_canvas.grid(row=0, column=0, rowspan=5)
        self.capturar_button.grid(row=2, column=1, padx=25, columnspan=3, pady=2)
        self.comentario_button.grid(row=3, column=1, columnspan=3, padx=5, pady=2)
        self.sair_button.grid(row=4, column=1, columnspan=3, padx=5, pady=2)
        self.distancia_label.grid(row=5, column=1, columnspan=3, padx=5, pady=2)
        self.ignore_distance_button.grid(row=6, column=1, columnspan=3, padx=5, pady=2)

    def hide(self) -> None:
        """Remove all camera-scene widgets from the layout."""
        for widget in [
            self.pu_id_frame, self.camera_canvas, self.capturar_button,
            self.sair_button, self.comentario_button, self.distancia_label,
            self.ignore_distance_button,
        ]:
            widget.grid_forget()

    # ------------------------------------------------------------------
    # Frame update
    # ------------------------------------------------------------------

    def update_frame(self, photo: tk.PhotoImage, distance_ok: bool, pu_filled: bool) -> None:
        """
        Refresh the preview canvas with *photo* and adjust the Capturar button.
        """
        self.camera_canvas.create_image(0, 0, anchor=tk.NW, image=photo)
        # Keep a reference so it isn't garbage-collected
        self.camera_canvas._photo_ref = photo  # type: ignore[attr-defined]

        can_capture = distance_ok and pu_filled
        self.capturar_button.config(state="normal" if can_capture else "disabled")

        if pu_filled:
            self.pu_entry.config(bg="#00ff00")
        else:
            self.pu_entry.config(bg="#d9534f")

    def set_distance_text(self, value: str) -> None:
        self.distancia_stringvar.set(value)
