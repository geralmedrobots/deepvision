"""
CameraManager
=============
Encapsulates the Intel RealSense depth pipeline and the external USB/tablet
webcam (OpenCV VideoCapture).  All hardware access lives here; the rest of
the application only calls the public API.
"""

import cv2
import numpy as np
import pyrealsense2 as rs
from collections import deque
from dataclasses import dataclass


@dataclass
class DistanceSnapshot:
    stable_m: float = 0.0
    raw_m: float = 0.0
    is_valid: bool = False
    valid_pixels: int = 0


class CameraManager:
    """Manages the RealSense depth camera and the tablet colour camera."""

    def __init__(self) -> None:
        self.pipeline: rs.pipeline | None = None
        self.cap: cv2.VideoCapture | None = None
        self.align: rs.align | None = None
        self.depth_scale: float = 0.0
        self.spatial_filter: rs.spatial_filter | None = None
        self.temporal_filter: rs.temporal_filter | None = None
        self.hole_filling_filter: rs.hole_filling_filter | None = None

        # Raw latest frames (populated by read_frame())
        self.depth_image: np.ndarray = np.zeros((720, 1280), dtype=np.uint16)
        self.color_image: np.ndarray = np.zeros((800, 1280, 3), dtype=np.uint8)
        self.tablet_colour: np.ndarray = np.zeros((1440, 2560, 3), dtype=np.uint8)

        # Distance thresholds (in meters; set by setup_pipeline)
        self.long_distance: float = 0.0
        self.short_distance: float = 0.0
        self._recent_distances_m: deque[float] = deque(maxlen=5)
        self._roi_half_size: int = 30
        self._invalid_frame_hold: int = 10
        self._invalid_streak: int = 0
        self._capture_hysteresis_m: float = 0.005
        self._distance_ok_state: bool = False
        self._last_distance_snapshot = DistanceSnapshot()
        self._last_stable_distance_m: float = 0.0
        self._max_step_per_frame_m: float = 0.015
        self._smoothing_alpha: float = 0.35

    # ------------------------------------------------------------------
    # Setup
    # ------------------------------------------------------------------

    def setup_pipeline(self) -> None:
        """Initialise the RealSense pipeline and derive distance thresholds."""
        self.pipeline = rs.pipeline()
        config = rs.config()
        config.enable_stream(rs.stream.depth, 1280, 720, rs.format.z16, 30)
        config.enable_stream(rs.stream.color, 1280, 720, rs.format.bgr8, 30)
        profile = self.pipeline.start(config)
        self.align = rs.align(rs.stream.color)
        self.depth_scale = profile.get_device().first_depth_sensor().get_depth_scale()
        self.spatial_filter = rs.spatial_filter()
        self.temporal_filter = rs.temporal_filter()
        self.hole_filling_filter = rs.hole_filling_filter()
        self.long_distance = 0.21
        self.short_distance = 0.19

    def setup_webcam(self) -> None:
        """Initialise the high-resolution tablet/webcam."""
        self.cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
        self.cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*"MJPG"))
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 2560)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 1440)

    # ------------------------------------------------------------------
    # Frame acquisition
    # ------------------------------------------------------------------

    def read_frame(self) -> bool:
        """
        Grab the latest frames from both cameras.

        Returns True if both depth and colour frames were obtained from the
        RealSense pipeline; False otherwise (e.g. pipeline not started yet).
        Updates self.depth_image, self.color_image, self.tablet_colour and the
        cached distance snapshot for this frame.
        """
        if self.pipeline is None or self.align is None:
            return False

        non_frames = self.pipeline.wait_for_frames()
        frames = self.align.process(non_frames)
        depth_frame = frames.get_depth_frame()
        color_frame = frames.get_color_frame()

        if not depth_frame or not color_frame:
            return False

        if self.spatial_filter is not None:
            depth_frame = self.spatial_filter.process(depth_frame)
        if self.temporal_filter is not None:
            depth_frame = self.temporal_filter.process(depth_frame)
        if self.hole_filling_filter is not None:
            depth_frame = self.hole_filling_filter.process(depth_frame)

        self.depth_image = np.asanyarray(depth_frame.get_data())
        self.color_image = np.asanyarray(color_frame.get_data())
        self._last_distance_snapshot = self._compute_distance_snapshot()

        if self.cap is not None:
            ret, tablet_frame = self.cap.read()
            if ret and tablet_frame is not None:
                self.tablet_colour = tablet_frame

        return True

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _centre_depth_roi(self) -> np.ndarray:
        """Return a square ROI around the image centre for depth sampling."""
        height, width = self.depth_image.shape[:2]
        center_y = height // 2
        center_x = width // 2
        half = self._roi_half_size
        return self.depth_image[
            max(0, center_y - half):min(height, center_y + half),
            max(0, center_x - half):min(width, center_x + half),
        ]

    def _compute_distance_snapshot(self) -> DistanceSnapshot:
        """Compute a stable distance snapshot for the most recent depth frame."""
        snapshot = DistanceSnapshot()
        if self.depth_scale <= 0:
            self._invalid_streak += 1
            return snapshot

        centre = self._centre_depth_roi()
        valid_depth = centre[centre > 0]
        snapshot.valid_pixels = int(valid_depth.size)

        if snapshot.valid_pixels < 100:
            self._invalid_streak += 1
            if self._last_stable_distance_m > 0 and self._invalid_streak <= self._invalid_frame_hold:
                snapshot.stable_m = self._last_stable_distance_m
            return snapshot

        self._invalid_streak = 0
        snapshot.is_valid = True
        snapshot.raw_m = float(np.median(valid_depth) * self.depth_scale)

        if self._last_stable_distance_m <= 0:
            stable_m = snapshot.raw_m
        else:
            delta_m = snapshot.raw_m - self._last_stable_distance_m
            limited_delta_m = float(np.clip(delta_m, -self._max_step_per_frame_m, self._max_step_per_frame_m))
            target_m = self._last_stable_distance_m + limited_delta_m
            stable_m = ((1.0 - self._smoothing_alpha) * self._last_stable_distance_m) + (self._smoothing_alpha * target_m)

        self._last_stable_distance_m = float(stable_m)
        self._recent_distances_m.append(self._last_stable_distance_m)
        snapshot.stable_m = float(np.median(np.asarray(self._recent_distances_m, dtype=np.float32)))
        self._last_stable_distance_m = snapshot.stable_m
        return snapshot

    def distance_snapshot(self) -> DistanceSnapshot:
        """Return the last distance snapshot computed during read_frame()."""
        return self._last_distance_snapshot

    def centre_depth_average(self) -> float:
        """Return the latest stable central depth estimate in meters."""
        return self._last_distance_snapshot.stable_m

    def centre_depth_centimeters(self) -> int:
        """Return the latest stable central depth estimate converted to centimeters."""
        return int(round(self._last_distance_snapshot.stable_m * 100))

    def is_at_capture_distance(self) -> bool:
        """True when the target is within the ideal capture range."""
        avg = self._last_distance_snapshot.stable_m
        if avg <= 0:
            return self._distance_ok_state and self._invalid_streak <= self._invalid_frame_hold

        if self._distance_ok_state:
            min_distance = self.short_distance - self._capture_hysteresis_m
            max_distance = self.long_distance + self._capture_hysteresis_m
        else:
            min_distance = self.short_distance
            max_distance = self.long_distance

        self._distance_ok_state = min_distance <= avg < max_distance
        return self._distance_ok_state

    def release(self) -> None:
        """Stop the pipeline and release the webcam."""
        self._recent_distances_m.clear()
        self._invalid_streak = 0
        self._distance_ok_state = False
        self._last_distance_snapshot = DistanceSnapshot()
        self._last_stable_distance_m = 0.0
        if self.pipeline is not None:
            self.pipeline.stop()
        if self.cap is not None:
            self.cap.release()
