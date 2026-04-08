from __future__ import annotations

from typing import Any

import cv2
import mediapipe as mp


class PoseService:
    """MediaPipe Pose 单帧关键点提取。"""

    def __init__(self) -> None:
        self._mp_pose = mp.solutions.pose
        self._pose = self._mp_pose.Pose(
            static_image_mode=False,
            model_complexity=1,
            enable_segmentation=False,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5,
        )
        self._landmark_enum = self._mp_pose.PoseLandmark
        self._selected_names = [
            "LEFT_SHOULDER",
            "RIGHT_SHOULDER",
            "LEFT_ELBOW",
            "RIGHT_ELBOW",
            "LEFT_WRIST",
            "RIGHT_WRIST",
            "LEFT_HIP",
            "RIGHT_HIP",
            "LEFT_KNEE",
            "RIGHT_KNEE",
            "LEFT_ANKLE",
            "RIGHT_ANKLE",
            "LEFT_HEEL",
            "RIGHT_HEEL",
            "LEFT_FOOT_INDEX",
            "RIGHT_FOOT_INDEX",
        ]

    def extract(self, frame_bgr: Any) -> dict[str, dict[str, float]]:
        frame_rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
        result = self._pose.process(frame_rgb)
        landmarks: dict[str, dict[str, float]] = {}
        if not result.pose_landmarks:
            return landmarks

        for name in self._selected_names:
            landmark = result.pose_landmarks.landmark[self._landmark_enum[name].value]
            landmarks[name.lower()] = {
                "x": float(landmark.x),
                "y": float(landmark.y),
                "z": float(landmark.z),
                "visibility": float(landmark.visibility),
            }
        return landmarks

    def close(self) -> None:
        self._pose.close()
