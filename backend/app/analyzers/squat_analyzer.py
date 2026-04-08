from __future__ import annotations

from typing import Any

import numpy as np

from backend.app.utils.geometry import angle_between_points


class SquatAnalyzer:
    def analyze(
        self,
        frames: list[dict[str, Any]],
        phases: list[dict[str, Any]],
    ) -> tuple[dict[str, Any], list[dict[str, Any]], list[str]]:
        centers = [frame["barbellCenter"] for frame in frames if frame["barbellCenter"]]
        issues: list[dict[str, Any]] = []
        suggestions: list[str] = []

        if centers:
            xs = np.array([point["x"] for point in centers], dtype=np.float32)
            ys = np.array([point["y"] for point in centers], dtype=np.float32)
            horizontal_range = float(xs.max() - xs.min())
            vertical_range = float(ys.max() - ys.min())
        else:
            horizontal_range = 0.0
            vertical_range = 0.0

        knee_angles = self._collect_knee_angles(frames)
        min_knee_angle = min(knee_angles) if knee_angles else None

        if horizontal_range > 40:
            issues.append(
                {
                    "code": "BAR_FORWARD_SHIFT",
                    "severity": "medium",
                    "message": "下蹲过程中杠铃水平偏移较明显，重心路径可能不够稳定。",
                    "evidence": {
                        "horizontalRangePx": round(horizontal_range, 2),
                        "phase": "descent/ascent",
                    },
                }
            )
            suggestions.append("尝试让杠铃路径更贴近中足上方，减少下蹲和起身过程中的明显前后漂移。")

        if min_knee_angle is not None and min_knee_angle > 95:
            issues.append(
                {
                    "code": "SQUAT_DEPTH_LIMITED",
                    "severity": "low",
                    "message": "最低点膝角偏大，当前下蹲深度可能偏浅。",
                    "evidence": {
                        "minKneeAngleDeg": round(float(min_knee_angle), 2),
                        "phase": "bottom",
                    },
                }
            )
            suggestions.append("如果训练目标允许，可以尝试在保持稳定的前提下略微增加下蹲深度。")

        metrics = {
            "barbellHorizontalRangePx": round(horizontal_range, 2),
            "barbellVerticalRangePx": round(vertical_range, 2),
            "minKneeAngleDeg": round(float(min_knee_angle), 2) if min_knee_angle is not None else None,
            "phaseCount": len(phases),
        }
        return metrics, issues, suggestions

    def _collect_knee_angles(self, frames: list[dict[str, Any]]) -> list[float]:
        values: list[float] = []
        for frame in frames:
            landmarks = frame["landmarks"]
            for side in ("left", "right"):
                hip = landmarks.get(f"{side}_hip")
                knee = landmarks.get(f"{side}_knee")
                ankle = landmarks.get(f"{side}_ankle")
                if not hip or not knee or not ankle:
                    continue
                if min(hip["visibility"], knee["visibility"], ankle["visibility"]) < 0.4:
                    continue
                angle = angle_between_points(
                    (hip["x"], hip["y"]),
                    (knee["x"], knee["y"]),
                    (ankle["x"], ankle["y"]),
                )
                if angle is not None:
                    values.append(angle)
        return values
