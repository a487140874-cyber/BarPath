from __future__ import annotations

from pathlib import Path
from typing import Any

import cv2

from backend.app.analyzers.advice_generator import AdviceGenerator
from backend.app.analyzers.benchpress_analyzer import BenchPressAnalyzer
from backend.app.analyzers.phase_segmenter import PhaseSegmenter
from backend.app.analyzers.squat_analyzer import SquatAnalyzer
from backend.app.models.dto import AnalysisRequest
from backend.app.models.enums import ExerciseType, TaskStatus
from backend.app.models.result_models import AnalysisResult
from backend.app.services.pose_service import PoseService
from backend.app.services.render_service import RenderService
from backend.app.services.storage_service import StorageService
from backend.app.services.tracking_service import TrackingService
from backend.app.services.video_service import VideoService


class AnalysisPipeline:
    def __init__(self) -> None:
        self.video_service = VideoService()
        self.storage_service = StorageService()
        self.render_service = RenderService()
        self.phase_segmenter = PhaseSegmenter()
        self.squat_analyzer = SquatAnalyzer()
        self.bench_analyzer = BenchPressAnalyzer()
        self.advice_generator = AdviceGenerator()

    def run(self, request: AnalysisRequest) -> AnalysisResult:
        self.video_service.validate_video(request.video_path)
        task_id, output_dir = self.storage_service.prepare_output_dir(request.output_root, request.task_id)
        output_video_path = output_dir / "analyzed_video.mp4"
        trajectory_image_path = output_dir / "barbell_trajectory.png"
        result_json_path = output_dir / "result.json"

        capture = self.video_service.open_capture(request.video_path)
        meta = self.video_service.read_meta(capture)
        pose_service = PoseService()
        tracking_service = TrackingService()

        ok, first_frame = capture.read()
        if not ok:
            capture.release()
            pose_service.close()
            raise RuntimeError("无法读取第一帧")

        init_box = tracking_service.select_or_validate_init_box(first_frame, request.barbell_init_box)
        tracking_service.initialize(first_frame, init_box)
        writer = self.video_service.create_writer(
            output_video_path,
            float(meta["fps"]),
            int(meta["width"]),
            int(meta["height"]),
        )

        frames: list[dict[str, Any]] = []
        centers: list[dict[str, float] | None] = []
        trajectory_points: list[tuple[int, int]] = []
        raw_rendered_frames: list[Any] = []
        frame_index = 0
        current_frame = first_frame

        try:
            while True:
                frame_for_draw = current_frame.copy()
                landmarks = pose_service.extract(current_frame)
                tracking_data = tracking_service.update(current_frame)
                center = tracking_data["barbellCenter"]
                if center:
                    centers.append(center)
                    trajectory_points.append((int(center["x"]), int(center["y"])))
                else:
                    centers.append(None)

                frame_record = {
                    "frameIndex": frame_index,
                    "timestampMs": int((frame_index / float(meta["fps"])) * 1000) if float(meta["fps"]) > 0 else 0,
                    "landmarks": landmarks,
                    "barbellBox": tracking_data["barbellBox"],
                    "barbellCenter": center,
                }
                frames.append(frame_record)

                self.render_service.draw_pose(frame_for_draw, landmarks)
                self.render_service.draw_barbell(frame_for_draw, tracking_data, trajectory_points)
                self.render_service.draw_header(frame_for_draw, frame_index, "processing")
                raw_rendered_frames.append(frame_for_draw)

                ok, next_frame = capture.read()
                if not ok:
                    break
                current_frame = next_frame
                frame_index += 1
        finally:
            capture.release()
            pose_service.close()
            cv2.destroyAllWindows()

        phases, frame_phase_names = self.phase_segmenter.segment(request.exercise_type, centers, float(meta["fps"]))

        for index, frame in enumerate(raw_rendered_frames):
            phase_name = frame_phase_names[index] if index < len(frame_phase_names) else "unknown"
            self.render_service.draw_header(frame, index, phase_name)
            writer.write(frame)
        writer.release()

        valid_centers = [point for point in centers if point]
        self.render_service.save_trajectory_plot(valid_centers, trajectory_image_path)
        metrics, issues, suggestions = self._run_analyzer(request.exercise_type, frames, phases)
        final_suggestions = self.advice_generator.build([item["message"] for item in issues], suggestions)

        result = AnalysisResult(
            taskId=task_id,
            exerciseType=request.exercise_type.value,
            status=TaskStatus.SUCCEEDED.value,
            videoMeta={
                "fps": round(float(meta["fps"]), 3),
                "frameCount": int(meta["frameCount"]),
                "width": int(meta["width"]),
                "height": int(meta["height"]),
                "durationSec": round(float(meta["durationSec"]), 3),
            },
            phases=phases,
            metrics=metrics,
            issues=issues,
            suggestions=final_suggestions,
            frames=frames,
            artifacts={
                "resultJson": str(result_json_path),
                "outputVideo": str(output_video_path),
                "trajectoryImage": str(trajectory_image_path),
            },
        )
        self.storage_service.write_json(result_json_path, result.to_dict())
        if request.show_preview:
            self.render_service.preview_video(output_video_path)
        return result

    def _run_analyzer(
        self,
        exercise_type: ExerciseType,
        frames: list[dict[str, Any]],
        phases: list[dict[str, Any]],
    ) -> tuple[dict[str, Any], list[dict[str, Any]], list[str]]:
        if exercise_type == ExerciseType.SQUAT:
            return self.squat_analyzer.analyze(frames, phases)
        return self.bench_analyzer.analyze(frames, phases)
