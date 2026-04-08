from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from backend.app.models.enums import ExerciseType


@dataclass(slots=True)
class AnalysisRequest:
    video_path: Path
    exercise_type: ExerciseType
    output_root: Path
    task_id: str | None = None
    barbell_init_box: dict[str, int] | None = None
    show_preview: bool = False
