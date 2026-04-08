from __future__ import annotations

import argparse
import json
from pathlib import Path

from backend.app.models.dto import AnalysisRequest
from backend.app.models.enums import ExerciseType


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="BarPath MVP 本地分析入口")
    parser.add_argument("--video", required=True, help="本地视频路径，支持 mp4")
    parser.add_argument(
        "--exercise",
        required=True,
        choices=[item.value for item in ExerciseType],
        help="动作类型：squat 或 bench_press",
    )
    parser.add_argument("--task-id", default=None, help="任务 ID，可不传，程序会自动生成")
    parser.add_argument("--output-root", default="backend/outputs", help="输出根目录，默认 backend/outputs")
    parser.add_argument("--barbell-box", default=None, help="杠铃首帧初始框，格式 x,y,w,h；不传则弹出首帧手动框选")
    parser.add_argument("--show-preview", action="store_true", help="分析完成后播放结果视频")
    return parser.parse_args()


def parse_barbell_box(raw: str | None) -> dict[str, int] | None:
    if not raw:
        return None
    values = [item.strip() for item in raw.split(",")]
    if len(values) != 4:
        raise ValueError("--barbell-box 格式必须是 x,y,w,h")
    x, y, w, h = [int(float(item)) for item in values]
    if w <= 0 or h <= 0:
        raise ValueError("杠铃框宽高必须大于 0")
    return {"x": x, "y": y, "w": w, "h": h}


def main() -> None:
    args = parse_args()
    from backend.app.pipelines.analysis_pipeline import AnalysisPipeline

    request = AnalysisRequest(
        video_path=Path(args.video).expanduser().resolve(),
        exercise_type=ExerciseType(args.exercise),
        output_root=Path(args.output_root).expanduser().resolve(),
        task_id=args.task_id,
        barbell_init_box=parse_barbell_box(args.barbell_box),
        show_preview=args.show_preview,
    )
    pipeline = AnalysisPipeline()
    result = pipeline.run(request)
    print(json.dumps(result.to_dict(), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
