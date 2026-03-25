"""
ROIEditor
=========
Manages the wound-boundary drawing canvas and multi-layer tissue masks.

Stages (in order):
  background → ferida → necrotico → infetado → sao
"""

import tkinter as tk

import cv2
import numpy as np
from PIL import Image, ImageTk

# Colour per tissue type (BGR, as used by OpenCV)
_STAGE_COLOURS: dict[str, tuple[int, int, int]] = {
    "ferida":    (255, 0, 0),
    "necrotico": (0, 255, 0),
    "background": (0, 0, 255),
    "infetado":  (127, 0, 255),
    "sao":       (85, 85, 85),
}

# Canvas draw colours (tkinter colour names)
_DRAW_COLOURS: dict[str, str] = {
    "ferida":    "green",
    "necrotico": "yellow",
    "background": "blue",
    "infetado":  "black",
    "sao":       "red",
}

_STAGE_ORDER = ["background", "ferida", "necrotico", "infetado", "sao"]


class ROIEditor:
    """
    Manages the multi-layer ROI drawing canvas.

    Attributes
    ----------
    canvas          The tkinter Canvas used for drawing (available after build()).
    current_stage   Name of the tissue type currently being drawn.
    images_for_mixed_roi
                    Dict mapping tissue-type names to coloured mask arrays
                    (720 × 1280 × 3, BGR).
    """

    def __init__(self) -> None:
        self.canvas: tk.Canvas | None = None
        self.current_stage: str = "background"

        # Per-stage point lists
        self._points: dict[str, list[int]] = {s: [] for s in _STAGE_ORDER}

        # Per-stage mask images
        self.images_for_mixed_roi: dict[str, np.ndarray] = {
            s: np.zeros((720, 1280, 3), dtype=np.uint8) for s in _STAGE_ORDER
        }

        # Source PIL image (set by load_image)
        self._source_image: Image.Image | None = None
        self.image_tk: ImageTk.PhotoImage | None = None

        self._last_x: int | None = None
        self._last_y: int | None = None

    # ------------------------------------------------------------------
    # Properties (convenience access to per-stage point lists)
    # ------------------------------------------------------------------

    @property
    def roi_background(self) -> list[int]:
        return self._points["background"]

    @property
    def roi_ferida(self) -> list[int]:
        return self._points["ferida"]

    @property
    def roi_necrotico(self) -> list[int]:
        return self._points["necrotico"]

    @property
    def roi_infetado(self) -> list[int]:
        return self._points["infetado"]

    @property
    def roi_sao(self) -> list[int]:
        return self._points["sao"]

    # Allow external code to set the lists directly (e.g. when loading a record)
    @roi_background.setter
    def roi_background(self, v: list[int]) -> None:
        self._points["background"] = v

    @roi_ferida.setter
    def roi_ferida(self, v: list[int]) -> None:
        self._points["ferida"] = v

    @roi_necrotico.setter
    def roi_necrotico(self, v: list[int]) -> None:
        self._points["necrotico"] = v

    @roi_infetado.setter
    def roi_infetado(self, v: list[int]) -> None:
        self._points["infetado"] = v

    @roi_sao.setter
    def roi_sao(self, v: list[int]) -> None:
        self._points["sao"] = v

    # ------------------------------------------------------------------
    # Build
    # ------------------------------------------------------------------

    def build(self, parent: tk.Widget) -> tk.Canvas:
        """Create and return the drawing Canvas, parented to *parent*."""
        self.canvas = tk.Canvas(parent)
        return self.canvas

    # ------------------------------------------------------------------
    # Image loading
    # ------------------------------------------------------------------

    def load_image(self, array: np.ndarray) -> None:
        """
        Load the captured image (BGR numpy array) into the editor.
        Also resets all drawn points.
        """
        self._source_image = Image.fromarray(array).resize((1280, 720))
        rgb_array = cv2.cvtColor(np.array(self._source_image), cv2.COLOR_BGR2RGB)
        self.image_tk = ImageTk.PhotoImage(image=Image.fromarray(rgb_array))
        self.reset_points()

    # ------------------------------------------------------------------
    # Stage management
    # ------------------------------------------------------------------

    def activate_stage(self, stage: str, canvas_widget: tk.Canvas | None = None) -> None:
        """Switch the active drawing stage and rebind canvas events."""
        self.current_stage = stage
        canvas = canvas_widget or self.canvas
        if canvas is None:
            return
        canvas.bind("<Button-1>", self.start_draw)
        canvas.bind("<B1-Motion>", lambda e: self.draw(e))

    # ------------------------------------------------------------------
    # Drawing
    # ------------------------------------------------------------------

    def start_draw(self, event: tk.Event) -> None:
        self._last_x, self._last_y = event.x, event.y

    def draw(self, event: tk.Event) -> None:
        if self.canvas is None or self._last_x is None:
            return
        colour = _DRAW_COLOURS.get(self.current_stage, "white")
        self.canvas.create_line(
            self._last_x, self._last_y, event.x, event.y,
            fill=colour, width=2, tags="line",
        )
        self._last_x, self._last_y = event.x, event.y
        self._points[self.current_stage].append(self._last_x)
        self._points[self.current_stage].append(self._last_y)

    def clean_lines(self) -> None:
        """Remove all drawn lines from the canvas (does not clear point data)."""
        if self.canvas is not None:
            self.canvas.delete("line")


    # ------------------------------------------------------------------
    # Mask creation
    # ------------------------------------------------------------------

    def create_mask(self, stage: str | None = None) -> None:
        """
        Rasterise the polygon for *stage* (defaults to current_stage) into
        self.images_for_mixed_roi[stage].
        """
        stage = stage or self.current_stage
        pts = self._points[stage]
        if not pts:
            return

        points = np.array(
            [[pts[i], pts[i + 1]] for i in range(0, len(pts), 2)], np.int32
        ).reshape((-1, 1, 2))

        img = np.zeros((720, 1280, 3), dtype=np.uint8)
        cv2.fillPoly(img, [points], _STAGE_COLOURS[stage])
        self.images_for_mixed_roi[stage] = img

    def get_composite_image(self) -> np.ndarray:
        """
        Return a single 720×1280 BGR image with all tissue layers composited.
        """
        out = self.images_for_mixed_roi["background"].copy()
        for key in ("ferida", "necrotico", "infetado", "sao"):
            layer = self.images_for_mixed_roi[key]
            mask = (layer != 0).any(axis=2)
            out[mask] = layer[mask]
        return out

    # ------------------------------------------------------------------
    # Reset
    # ------------------------------------------------------------------

    def reset_points(self) -> None:
        """Clear all drawn point lists (but keep mask images)."""
        for stage in _STAGE_ORDER:
            self._points[stage] = []
        self._last_x = self._last_y = None

    def reset_all(self) -> None:
        """Full reset: points and mask images."""
        self.reset_points()
        self.images_for_mixed_roi = {
            s: np.zeros((720, 1280, 3), dtype=np.uint8) for s in _STAGE_ORDER
        }
