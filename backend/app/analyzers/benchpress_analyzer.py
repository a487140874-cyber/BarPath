from __future__ import annotations

from typing import Any

import numpy as np

from backend.app.utils.geometry import angle_between_points


class BenchPressAnalyzer:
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
            lowest_y = float(ys.max())
        else:
            horizontal_range = 0.0
            vertical_range = 0.0
            lowest_y = 0.0

        elbow_angles = self._collect_elbow_angles(frames)
        min_elbow_angle = min(elbow_angles) if elbow_angles else None

        if horizontal_range > 55:
            issues.append(
                {
                    "code": "PRESS_PATH_DRIFT",
                    "severity": "medium",
                    "message": "卧推过程中杠铃横向漂移偏大，推举路径稳定性一般。",
                    "evidence": {
                        "horizontalRangePx": round(horizontal_range, 2),
                        "phase": "lowering/pressing",
                    },
                }
            )
            suggestions.append("尝试让下放和推起路径更加连续，减少明显的前后漂移。")

        if min_elbow_angle is not None and min_elbow_angle > 100:
            issues.append(
                {
                    "code": "BOTTOM_POSITION_HIGH",
                    "severity": "low",
                    "message": "最低点肘角仍然偏大，杠铃下放位置可能偏高。",
                    "evidence": {
                        "minElbowAngleDeg": round(float(min_elbow_angle), 2),
                        "phase": "chest_bottom",
                    },
                }
            )
            suggestions.append("如果肩部状态允许，可以尝试让最低点更稳定并保持一致。")

        metrics = {
            "barbellHorizontalRangePx": round(horizontal_range, 2),
            "barbellVerticalRangePx": round(vertical_range, 2),
            "barbellLowestYPx": round(lowest_y, 2),
            "minElbowAngleDeg": round(float(min_elbow_angle), 2) if min_elbow_angle is not None else None,
            "phaseCount": len(phases),
        }
        return metrics, issues, suggestions

    def _collect_elbow_angles(self, frames: list[dict[str, Any]]) -> list[float]:
        values: list[float] = []
        for frame in frames:
            landmarks = frame["landmarks"]
            for side in ("left", "right"):
                shoulder = landmarks.get(f"{side}_shoulder")
                elbow = landmarks.get(f"{side}_elbow")
                wrist = landmarks.get(f"{side}_wrist")
                if not shoulder or not elbow or not wrist:
                    continue
                if min(shoulder["visibility"], elbow["visibility"], wrist["visibility"]) < 0.4:
                    continue
                angle = angle_between_points(
                    (shoulder["x"], shoulder["y"]),
                    (elbow["x"], elbow["y"]),
                    (wrist["x"], wrist["y"]),
                )
                if angle is not None:
                    values.append(angle)
        return values
