from __future__ import annotations

from typing import Any

import cv2

from backend.app.utils.display import resize_to_fit
from backend.app.utils.smoothing import MovingAverageSmoother


class TrackingService:
    """首帧人工初始化 + OpenCV Tracker 跟踪。"""

    def __init__(self) -> None:
        self._tracker = None
        self._x_smoother = MovingAverageSmoother(5)
        self._y_smoother = MovingAverageSmoother(5)

    def select_or_validate_init_box(
        self,
        first_frame: Any,
        init_box: dict[str, int] | None,
    ) -> tuple[int, int, int, int]:
        if init_box is None:
            preview_frame, scale = resize_to_fit(first_frame)
            window_name = "Select Barbell ROI"
            cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)
            cv2.imshow(window_name, preview_frame)
            roi = cv2.selectROI(window_name, preview_frame, fromCenter=False, showCrosshair=True)
            cv2.destroyWindow("Select Barbell ROI")
            x, y, w, h = [int(v) for v in roi]
            if scale > 0:
                x = int(round(x / scale))
                y = int(round(y / scale))
                w = int(round(w / scale))
                h = int(round(h / scale))
        else:
            x = int(init_box["x"])
            y = int(init_box["y"])
            w = int(init_box["w"])
            h = int(init_box["h"])

        if w <= 0 or h <= 0:
            raise ValueError("无效杠铃框，请重新选择")
        return x, y, w, h

    def _build_tracker(self) -> Any:
        factories = [
            lambda: cv2.legacy.TrackerCSRT_create(),
            lambda: cv2.TrackerCSRT_create(),
            lambda: cv2.legacy.TrackerKCF_create(),
            lambda: cv2.TrackerKCF_create(),
            lambda: cv2.legacy.TrackerMIL_create(),
            lambda: cv2.TrackerMIL_create(),
        ]
        for factory in factories:
            try:
                return factory()
            except AttributeError:
                continue
        raise RuntimeError("当前 OpenCV 未包含可用 Tracker，请安装 opencv-contrib-python")

    def initialize(self, first_frame: Any, init_box: tuple[int, int, int, int]) -> None:
        self._tracker = self._build_tracker()
        self._tracker.init(first_frame, tuple(init_box))

    def update(self, frame: Any) -> dict[str, Any]:
        if self._tracker is None:
            raise RuntimeError("Tracker 尚未初始化")

        ok, box = self._tracker.update(frame)
        if not ok:
            return {"tracked": False, "barbellBox": None, "barbellCenter": None}

        x, y, w, h = [int(v) for v in box]
        center_x = self._x_smoother.update(x + w / 2.0)
        center_y = self._y_smoother.update(y + h / 2.0)
        return {
            "tracked": True,
            "barbellBox": {"x": x, "y": y, "w": w, "h": h},
            "barbellCenter": {"x": float(center_x), "y": float(center_y)},
        }
