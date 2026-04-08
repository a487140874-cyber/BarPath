from __future__ import annotations

from pathlib import Path

import cv2


class VideoService:
    def validate_video(self, video_path: Path) -> None:
        if not video_path.exists():
            raise FileNotFoundError(f"视频不存在: {video_path}")
        if video_path.suffix.lower() not in {".mp4", ".mov", ".m4v"}:
            raise ValueError("当前仅支持 mp4 / mov / m4v")

    def open_capture(self, video_path: Path) -> cv2.VideoCapture:
        capture = cv2.VideoCapture(str(video_path))
        if not capture.isOpened():
            raise RuntimeError(f"无法打开视频: {video_path}")
        return capture

    def read_meta(self, capture: cv2.VideoCapture) -> dict[str, float | int]:
        fps = float(capture.get(cv2.CAP_PROP_FPS) or 0.0)
        frame_count = int(capture.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
        width = int(capture.get(cv2.CAP_PROP_FRAME_WIDTH) or 0)
        height = int(capture.get(cv2.CAP_PROP_FRAME_HEIGHT) or 0)
        duration_sec = frame_count / fps if fps > 0 else 0.0
        return {
            "fps": fps,
            "frameCount": frame_count,
            "width": width,
            "height": height,
            "durationSec": duration_sec,
        }

    def create_writer(self, output_path: Path, fps: float, width: int, height: int) -> cv2.VideoWriter:
        fourcc = cv2.VideoWriter_fourcc(*"mp4v")
        writer = cv2.VideoWriter(str(output_path), fourcc, fps or 25.0, (width, height))
        if not writer.isOpened():
            raise RuntimeError(f"无法创建输出视频: {output_path}")
        return writer
