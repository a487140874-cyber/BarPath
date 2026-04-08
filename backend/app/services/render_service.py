from __future__ import annotations

from pathlib import Path
from typing import Any

import cv2
import matplotlib.pyplot as plt
import numpy as np

from backend.app.utils.display import compute_fit_size, resize_to_fit


class RenderService:
    def draw_pose(self, frame: Any, landmarks: dict[str, dict[str, float]]) -> None:
        height, width = frame.shape[:2]
        pairs = [
            ("left_shoulder", "right_shoulder"),
            ("left_shoulder", "left_elbow"),
            ("left_elbow", "left_wrist"),
            ("right_shoulder", "right_elbow"),
            ("right_elbow", "right_wrist"),
            ("left_shoulder", "left_hip"),
            ("right_shoulder", "right_hip"),
            ("left_hip", "right_hip"),
            ("left_hip", "left_knee"),
            ("left_knee", "left_ankle"),
            ("right_hip", "right_knee"),
            ("right_knee", "right_ankle"),
            ("left_ankle", "left_heel"),
            ("left_heel", "left_foot_index"),
            ("right_ankle", "right_heel"),
            ("right_heel", "right_foot_index"),
        ]
        for start_name, end_name in pairs:
            if start_name not in landmarks or end_name not in landmarks:
                continue
            start = landmarks[start_name]
            end = landmarks[end_name]
            if min(start["visibility"], end["visibility"]) < 0.2:
                continue
            start_pt = (int(start["x"] * width), int(start["y"] * height))
            end_pt = (int(end["x"] * width), int(end["y"] * height))
            cv2.line(frame, start_pt, end_pt, (0, 255, 0), 2)

        for point in landmarks.values():
            if point["visibility"] < 0.2:
                continue
            center = (int(point["x"] * width), int(point["y"] * height))
            cv2.circle(frame, center, 4, (0, 200, 255), -1)

    def draw_barbell(self, frame: Any, tracking_data: dict[str, Any], trajectory: list[tuple[int, int]]) -> None:
        box = tracking_data.get("barbellBox")
        center = tracking_data.get("barbellCenter")
        if box:
            x, y, w, h = box["x"], box["y"], box["w"], box["h"]
            cv2.rectangle(frame, (x, y), (x + w, y + h), (255, 120, 0), 2)
        if center:
            center_pt = (int(center["x"]), int(center["y"]))
            cv2.circle(frame, center_pt, 5, (0, 0, 255), -1)
        if len(trajectory) > 1:
            cv2.polylines(frame, [np.array(trajectory, dtype=np.int32)], False, (255, 0, 255), 2)

    def draw_header(self, frame: Any, frame_index: int, phase_name: str) -> None:
        cv2.rectangle(frame, (8, 8), (330, 42), (0, 0, 0), -1)
        cv2.putText(
            frame,
            f"Frame: {frame_index} | Phase: {phase_name}",
            (12, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (255, 255, 255),
            2,
            cv2.LINE_AA,
        )

    def save_trajectory_plot(self, centers: list[dict[str, float]], output_path: Path) -> None:
        xs = [point["x"] for point in centers]
        ys = [point["y"] for point in centers]
        plt.figure(figsize=(8, 5))
        plt.plot(xs, ys, marker="o", markersize=2, linewidth=1.5)
        plt.gca().invert_yaxis()
        plt.title("Barbell Trajectory")
        plt.xlabel("X (pixel)")
        plt.ylabel("Y (pixel)")
        plt.grid(True, linestyle="--", alpha=0.4)
        plt.tight_layout()
        plt.savefig(output_path, dpi=150)
        plt.close()

    def preview_video(self, video_path: Path) -> None:
        capture = cv2.VideoCapture(str(video_path))
        window_name = "Analyzed Video"
        cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)
        target_size_initialized = False
        while capture.isOpened():
            ok, frame = capture.read()
            if not ok:
                break
            if not target_size_initialized:
                height, width = frame.shape[:2]
                fit_width, fit_height, _ = compute_fit_size(width, height)
                cv2.resizeWindow(window_name, fit_width, fit_height)
                target_size_initialized = True
            preview_frame, _ = resize_to_fit(frame)
            cv2.imshow(window_name, preview_frame)
            key = cv2.waitKey(25)
            if key == 27:
                break
        capture.release()
        cv2.destroyAllWindows()
