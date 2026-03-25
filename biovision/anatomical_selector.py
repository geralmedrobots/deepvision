"""
AnatomicalSelector
==================
Manages the body-region map canvas: loading the anatomical images, tracking
which regions have been clicked, drawing the overlay highlights.
"""

import tkinter as tk

from PIL import Image, ImageTk


# ---------------------------------------------------------------------------
# Region coordinate data
# ---------------------------------------------------------------------------

REGION_COORDS: dict[str, list[int]] = {
    "Ombro direito": [0, 45, 16, 90, 82],
    "Clavicula direita": [0, 93, 5, 129, 34],
    "Clavicula esquerda": [0, 135, 5, 170, 34],
    "Ombro esquerdo": [0, 170, 16, 215, 82],
    "Mama direita": [0, 81, 65, 124, 133],
    "Esterno": [0, 126, 65, 137, 133],
    "Mama esquerda": [0, 140, 65, 183, 133],
    "Braco direito": [0, 49, 90, 80, 165],
    "Cotovelo direito (fossa cubital)": [0, 45, 175, 74, 217],
    "Antebraco direito": [0, 40, 224, 67, 323],
    "Palma da mao direita": [0, 22, 316, 54, 361],
    "Dedos da mao direita": [0, 23, 369, 53, 412],
    "Braco esquerdo": [0, 177, 90, 208, 165],
    "Cotovelo esquerdo (fossa cubital)": [0, 179, 174, 218, 218],
    "Antebraço esquerdo": [0, 186, 226, 226, 312],
    "Palma da mao esquerda": [0, 203, 315, 235, 360],
    "Dedos da mao esquerda": [0, 204, 366, 234, 412],
    "Hipocondrio direito": [0, 83, 142, 113, 187],
    "Epigastrio": [0, 117, 142, 147, 187],
    "Hipocondrio esquerdo": [0, 151, 142, 181, 187],
    "Flanco direito": [0, 88, 195, 112, 246],
    "Regiao umbilical": [0, 120, 195, 144, 246],
    "Flanco esquerdo": [0, 148, 195, 172, 246],
    "Fossa iliaca direita": [0, 84, 254, 111, 284],
    "Hipogastrico": [0, 117, 254, 144, 284],
    "Fossa iliaca esquerda": [0, 148, 254, 175, 284],
    "Regiao inguinal direita": [0, 89, 287, 115, 340],
    "Regiao inguinal esquerda": [0, 145, 287, 170, 340],
    "Coxa anterior direita": [0, 77, 378, 123, 530],
    "Joelho direito (patelar)": [0, 87, 534, 122, 576],
    "Perna anterior direita (tibial)": [0, 88, 588, 126, 730],
    "Tornozelo direito (maleolo medial)": [0, 104, 736, 127, 778],
    "Dorso do pe direito": [0, 92, 777, 122, 813],
    "Coxa anterior esquerda": [0, 134, 378, 180, 530],
    "Joelho esquerdo (patelar)": [0, 142, 534, 175, 576],
    "Perna anterior esquerda (tibial)": [0, 137, 588, 170, 730],
    "Tornozelo esquerdo (maleolo medial)": [0, 143, 736, 157, 778],
    "Dorso do pe esquerdo": [0, 139, 783, 169, 812],
    "Ocipital": [0, 349, 9, 400, 54],
    "Nuca": [0, 349, 63, 400, 97],
    "Pescoco": [0, 349, 101, 405, 155],
    "Escapula esquerda": [0, 318, 174, 360, 255],
    "Regiao Interescapular": [0, 366, 174, 383, 255],
    "Escapula direita": [0, 387, 174, 426, 255],
    "Regiao lombar esquerda": [0, 324, 259, 367, 332],
    "Regiao intervertebral": [0, 370, 259, 379, 332],
    "Regiao lombar direita": [0, 380, 259, 420, 332],
    "Regiao sacrococcigea": [0, 352, 345, 397, 379],
    "Nadega esquerda": [0, 324, 385, 373, 444],
    "Nadega direita": [0, 377, 385, 426, 444],
    "Coxa posterior esquerda": [0, 321, 447, 365, 562],
    "Coxa posterior direita": [0, 378, 447, 422, 562],
    "Fossa poplitea esquerda": [0, 331, 570, 367, 616],
    "Fossa poplitea direita": [0, 380, 570, 415, 616],
    "Perna posterior esquerda": [0, 329, 623, 368, 771],
    "Perna posterior direita": [0, 381, 623, 420, 771],
    "Braco posterior esquerdo": [0, 289, 170, 319, 279],
    "Cotovelo esquerdo": [0, 282, 285, 318, 320],
    "Antebraco posterior esquerdo": [0, 275, 326, 309, 402],
    "Dorso da mao esquerda": [0, 255, 408, 298, 448],
    "Braco posterior direito": [0, 423, 170, 453, 278],
    "Cotovelo direito": [0, 428, 285, 469, 320],
    "Antebraco posterior direito": [0, 434, 329, 469, 398],
    "Dorso da mao direita": [0, 452, 408, 489, 448],
    "Fronte": [0, 25, 19, 217, 263],
    "Nariz": [0, 92, 362, 153, 540],
    "Hemiface direita": [0, 149, 277, 222, 673],
    "Hemiface esquerda": [0, 14, 277, 87, 673],
    "Labio superior": [0, 86, 545, 162, 580],
    "Labio inferior": [0, 86, 585, 160, 622],
    "Menton (Queixo)": [0, 87, 619, 167, 710],
    "Pescoco anterior": [0, 49, 706, 213, 816],
    "Planta do pe esquerdo": [0, 254, 54, 365, 576],
    "Calcanhar esquerdo": [0, 269, 589, 367, 766],
    "Planta do pe direito": [0, 367, 54, 484, 576],
    "Calcanhar direito": [0, 384, 587, 473, 766],
}

# Indices 0-63 → anterior/posterior body views; 64+ → face/feet views
_FRONT_BACK_SLICE = slice(0, 64)
_FACE_FEET_SLICE = slice(64, None)

# Anatomical image paths and visibility flags
# [front_path, front_visible, back_path, back_visible, face_path, _, feet_path, _]
_DEFAULT_IMAGES: list = [
    "assets/fp.jpg",
    True,
    "assets/pp_new.png",
    True,
    "assets/face anterior.jpg",
    False,
    "assets/pé.jpg",
    False,
]


class AnatomicalSelector:
    """
    Owns the body-map canvas and all region-selection state.

    Attributes
    ----------
    canvas      The tkinter Canvas widget (available after build()).
    """

    def __init__(self) -> None:
        # Per-region click counters (odd = selected)
        self.num_click: dict[str, list[int]] = {
            name: list(data) for name, data in REGION_COORDS.items()
        }
        # Image list: [path, visible, path, visible, …]
        self._images: list = list(_DEFAULT_IMAGES)

        self.canvas: tk.Canvas | None = None
        self._toggle_button: tk.Button | None = None

    # ------------------------------------------------------------------
    # Build
    # ------------------------------------------------------------------

    def build(self, parent: tk.Widget) -> "tk.LabelFrame":
        """Create and return the LabelFrame containing the Canvas, embedded in *parent*."""
        frame = tk.LabelFrame(parent, text="Localização Anatómica Exacta")

        self.canvas = tk.Canvas(frame, width=500, height=820)
        self.canvas.grid(column=0, row=0)
        self.canvas.bind("<Button-1>", self.save_selection)
        self.canvas.image_refs: list = []  # type: ignore[assignment]

        self._toggle_button = tk.Button(
            self.canvas,
            text="--->",
            font=("Segoe UI", 12, "bold"),
            fg="#2e2e2e",
            bg="#d9d9d9",
            relief="raised",
            bd=2,
            command=self.toggle_view,
        )

        return frame

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def save_selection(self, event: tk.Event) -> None:
        """Toggle the region under the click point and redraw."""
        x, y = event.x, event.y
        items = list(self.num_click.items())

        if self._showing_front_back():
            region_items = items[_FRONT_BACK_SLICE]
        else:
            region_items = items[_FACE_FEET_SLICE]

        for name, coords in region_items:
            _, x1, y1, x2, y2 = coords
            if x1 <= x <= x2 and y1 <= y <= y2:
                self.num_click[name][0] += 1
                break

        self.redraw()

    def toggle_view(self) -> None:
        """Switch between front/back and face/feet views."""
        self._images = [
            not v if isinstance(v, bool) else v for v in self._images
        ]
        self.redraw()

    def redraw(self) -> None:
        """Repaint the canvas with the current anatomical images and overlays."""
        if self.canvas is None:
            return

        self.canvas.delete("all")
        self.canvas.image_refs = []  # type: ignore[attr-defined]

        # Always show the toggle button
        self.canvas.create_window(
            450, 0, window=self._toggle_button, anchor="nw"
        )

        if self._showing_front_back():
            self._draw_image(self._images[0], 0)
            self._draw_image(self._images[2], 250)
            selected_items = list(self.num_click.items())[_FRONT_BACK_SLICE]
        else:
            self._draw_image(self._images[4], 0)
            self._draw_image(self._images[6], 250)
            selected_items = list(self.num_click.items())[_FACE_FEET_SLICE]

        for _name, coords in selected_items:
            clicks, x1, y1, x2, y2 = coords
            if clicks % 2 == 1:
                self.canvas.create_rectangle(
                    x1, y1, x2, y2,
                    fill="blue", stipple="gray25", outline="blue",
                )

    def get_selected_locations(self) -> list[str]:
        """Return names of all currently-selected regions."""
        return [
            name
            for name, coords in self.num_click.items()
            if coords[0] % 2 == 1
        ]

    def set_locations(self, names: list[str]) -> None:
        """Mark *names* as selected (all others are deselected)."""
        self.reset()
        for name in names:
            if name in self.num_click:
                self.num_click[name][0] = 1

    def reset(self) -> None:
        """Clear all selections."""
        for name in self.num_click:
            self.num_click[name][0] = 0

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _showing_front_back(self) -> bool:
        return bool(self._images[1])

    def _draw_image(self, path: str, x_offset: int) -> None:
        img = ImageTk.PhotoImage(Image.open(path).resize((250, 820)))
        self.canvas.create_image(x_offset, 0, anchor="nw", image=img)
        self.canvas.image_refs.append(img)  # type: ignore[attr-defined]
