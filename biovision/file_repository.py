"""
FileRepository
==============
All disk I/O for the BioVision application: path management, JSON records,
image writing, PU-hex tracking.
"""

import hashlib
import json
import os

import cv2
import numpy as np
from PIL import Image


class FileRepository:
    """Handles all file-system operations for the application."""

    def __init__(self, base_path: str = "BioVision") -> None:
        self.path: str = base_path
        self.latest_photo_name: str = ""

    # ------------------------------------------------------------------
    # Initialisation
    # ------------------------------------------------------------------

    def setup_path(self) -> None:
        """Create the base directory and the PU-hex-count JSON if needed."""
        if not os.path.exists(self.path):
            os.makedirs(self.path)
        try:
            with open(self.make_path("pu_hex_count", ".json"), "x") as f:
                f.write("{}")
        except FileExistsError:
            pass

    # ------------------------------------------------------------------
    # Path helpers
    # ------------------------------------------------------------------

    def make_path(self, filename: str, ext: str = "") -> str:
        return f"{self.path}/{filename}{ext}"

    # ------------------------------------------------------------------
    # Hashing
    # ------------------------------------------------------------------

    @staticmethod
    def get_pu_hexdigest(pu: str) -> str:
        return hashlib.sha256(pu.encode("utf-8")).hexdigest()

    # ------------------------------------------------------------------
    # Record persistence
    # ------------------------------------------------------------------

    def save_record(
        self,
        dados: dict,
        photo_name: str,
        rgb_photo: np.ndarray,
        depth_photo: np.ndarray,
        taken_photo: np.ndarray,
        images_for_mixed_roi: dict[str, np.ndarray],
    ) -> None:
        """
        Write the JSON record and all associated image files to disk.

        Parameters
        ----------
        dados               Patient/wound metadata dict.
        photo_name          Timestamp-based filename stem (no extension).
        rgb_photo           Rotated colour image from the RealSense sensor.
        depth_photo         Rotated depth image.
        taken_photo         Full-resolution tablet image at capture time.
        images_for_mixed_roi  Dict of per-tissue-type coloured masks.
        """
        # JSON record
        if photo_name:
            record_path = self.make_path(photo_name, ".json")
        else:
            record_path = self.make_path(self.latest_photo_name, ".json")
        with open(record_path, "w", encoding="utf-8") as f:
            json.dump(dados, f, ensure_ascii=False, indent=4)

        # Image files
        if photo_name:
            cv2.imwrite(self.make_path(photo_name, "_cam.png"), rgb_photo)
            cv2.imwrite(self.make_path(photo_name + "_depth", ".png"), depth_photo)
            cv2.imwrite(self.make_path(photo_name, ".png"), taken_photo)

            # Composite ROI image
            out = images_for_mixed_roi["background"].copy()
            for key in ("ferida", "necrotico", "infetado", "sao"):
                layer = images_for_mixed_roi[key]
                mask = (layer != 0).any(axis=2)
                out[mask] = layer[mask]

            Image.fromarray(out).resize((2560, 1440)).save(
                self.make_path(photo_name + "_mixed_roi", ".png")
            )

    def save_json_only(self, name_stem: str, dados: dict) -> None:
        """Write only the JSON record (used when re-opening existing entries)."""
        with open(self.make_path(name_stem, ".json"), "w", encoding="utf-8") as f:
            json.dump(dados, f, ensure_ascii=False, indent=4)

    # ------------------------------------------------------------------
    # PU-hex count
    # ------------------------------------------------------------------

    def count_pu(self, pu_hex: str, id_ferida: str) -> int:
        """Return the number of records for this patient / wound ID."""
        with open(self.make_path("pu_hex_count", ".json"), "r", encoding="utf-8") as f:
            data = json.load(f)
        return data.get(pu_hex, {}).get(id_ferida, 0)

    def get_ids_for_pu(self, pu_hex: str) -> list[str]:
        """Return list of wound IDs recorded for a patient hash."""
        with open(self.make_path("pu_hex_count", ".json"), "r", encoding="utf-8") as f:
            data = json.load(f)
        return list(data.get(pu_hex, {}).keys())

    def increment_pu_count(self, pu_hex: str, id_ferida: str) -> None:
        """Increment (or create) the counter for this patient / wound ID."""
        path = self.make_path("pu_hex_count", ".json")
        with open(path, "r+", encoding="utf-8") as f:
            data = json.load(f)
            if pu_hex not in data:
                data[pu_hex] = {}
            data[pu_hex][id_ferida] = data[pu_hex].get(id_ferida, 0) + 1
            f.seek(0)
            json.dump(data, f)
            f.truncate()

    # ------------------------------------------------------------------
    # Record listing / loading
    # ------------------------------------------------------------------

    def list_record_stems(self) -> list[str]:
        """Return JSON record filename stems (without extension), newest first."""
        try:
            files = [
                f for f in os.listdir(self.path)
                if f.endswith(".json") and f != "pu_hex_count.json"
            ]
        except FileNotFoundError:
            return []
        return [f[:-5] for f in reversed(sorted(files))]

    def load_record(self, name_stem: str) -> dict:
        """Load and return the JSON record for *name_stem*."""
        with open(self.make_path(name_stem, ".json"), "r", encoding="utf-8") as f:
            return json.load(f)

    def records_needing_comment(self, max_recent: int = 3) -> list[str]:
        """
        Return image filenames for records that need a comment review.
        Includes every record with an empty comment plus up to *max_recent*
        other recent records.
        """
        result: list[str] = []
        counter = 0
        for stem in self.list_record_stems():
            try:
                data = self.load_record(stem)
            except Exception:
                continue
            if data.get("comentario", "").strip() == "":
                result.append(stem + ".png")
            elif counter < max_recent:
                counter += 1
                result.append(stem + ".png")
        return result
