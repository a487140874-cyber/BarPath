from __future__ import annotations

from typing import Any

import cv2


def get_screen_size() -> tuple[int, int]:
    """读取屏幕分辨率，失败时回退到常见尺寸。"""
    try:
        import tkinter as tk

        root = tk.Tk()
        root.withdraw()
        width = int(root.winfo_screenwidth())
        height = int(root.winfo_screenheight())
        root.destroy()
        return width, height
    except Exception:
        return 1920, 1080


def compute_fit_size(frame_width: int, frame_height: int, margin: int = 120) -> tuple[int, int, float]:
    screen_width, screen_height = get_screen_size()
    max_width = max(320, screen_width - margin)
    max_height = max(240, screen_height - margin)

    scale = min(max_width / frame_width, max_height / frame_height, 1.0)
    resized_width = max(1, int(frame_width * scale))
    resized_height = max(1, int(frame_height * scale))
    return resized_width, resized_height, scale


def resize_to_fit(frame: Any, margin: int = 120) -> tuple[Any, float]:
    height, width = frame.shape[:2]
    resized_width, resized_height, scale = compute_fit_size(width, height, margin=margin)
    if scale >= 0.999:
        return frame.copy(), 1.0
    resized = cv2.resize(frame, (resized_width, resized_height), interpolation=cv2.INTER_AREA)
    return resized, scale
