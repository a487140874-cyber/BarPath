from __future__ import annotations

import numpy as np

from backend.app.models.enums import ExerciseType


class PhaseSegmenter:
    """基于杠铃纵向轨迹做最小阶段切分。"""

    def segment(
        self,
        exercise_type: ExerciseType,
        barbell_centers: list[dict[str, float] | None],
        fps: float,
    ) -> tuple[list[dict[str, int | str]], list[str]]:
        valid_points = [point for point in barbell_centers if point is not None]
        if len(valid_points) < 3:
            phases = [{"name": "unknown", "startFrame": 0, "endFrame": max(0, len(barbell_centers) - 1)}]
            return phases, ["unknown"] * len(barbell_centers)

        y_values = np.array([point["y"] if point else np.nan for point in barbell_centers], dtype=np.float32)
        valid_mask = ~np.isnan(y_values)
        valid_indices = np.where(valid_mask)[0]
        y_interp = np.interp(np.arange(len(y_values)), valid_indices, y_values[valid_mask])

        bottom_idx = int(np.argmax(y_interp))
        end_idx = len(y_interp) - 1
        bottom_window = max(1, int(round((fps or 25.0) * 0.12)))
        phase_names = (
            ["start", "descent", "bottom", "ascent", "lockout"]
            if exercise_type == ExerciseType.SQUAT
            else ["start", "lowering", "chest_bottom", "pressing", "lockout"]
        )

        phases = [
            {"name": phase_names[0], "startFrame": 0, "endFrame": 0},
            {"name": phase_names[1], "startFrame": 0, "endFrame": max(0, bottom_idx - bottom_window)},
            {"name": phase_names[2], "startFrame": max(0, bottom_idx - bottom_window), "endFrame": min(end_idx, bottom_idx + bottom_window)},
            {"name": phase_names[3], "startFrame": min(end_idx, bottom_idx + bottom_window), "endFrame": max(bottom_idx + bottom_window, end_idx - 1)},
            {"name": phase_names[4], "startFrame": max(0, end_idx - 1), "endFrame": end_idx},
        ]

        frame_phase_names = []
        for frame_index in range(len(barbell_centers)):
            frame_phase_names.append(self._phase_for_frame(frame_index, phases))
        return phases, frame_phase_names

    @staticmethod
    def _phase_for_frame(frame_index: int, phases: list[dict[str, int | str]]) -> str:
        for phase in phases:
            if phase["startFrame"] <= frame_index <= phase["endFrame"]:
                return str(phase["name"])
        return str(phases[-1]["name"])
