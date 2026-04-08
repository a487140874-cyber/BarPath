from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from backend.app.utils.time_utils import build_task_id


class StorageService:
    def prepare_output_dir(self, output_root: Path, task_id: str | None) -> tuple[str, Path]:
        resolved_task_id = task_id or build_task_id("barpath")
        output_dir = output_root / resolved_task_id
        output_dir.mkdir(parents=True, exist_ok=True)
        return resolved_task_id, output_dir

    def write_json(self, path: Path, data: dict[str, Any]) -> None:
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
