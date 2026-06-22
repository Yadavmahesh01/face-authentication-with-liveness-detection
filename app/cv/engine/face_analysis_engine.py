from pathlib import Path

import cv2
import mediapipe as mp
import numpy as np

from mediapipe.tasks import python
from mediapipe.tasks.python import vision

from app.cv.engine.face_data import FaceData


class FaceAnalysisEngine:

    def __init__(self):

        self.model_path = str(
            Path(
                "storage/models/mediapipe/face_landmarker.task"
            )
        )

        base_options = python.BaseOptions(
            model_asset_path=self.model_path
        )

        options = vision.FaceLandmarkerOptions(
            base_options=base_options,
            num_faces=1,
            output_face_blendshapes=True,
            output_facial_transformation_matrixes=True
        )

        self.landmarker = (
            vision.FaceLandmarker.create_from_options(
                options
            )
        )

    def analyze(
        self,
        frame: np.ndarray
    ) -> FaceData:

        h, w, _ = frame.shape

        rgb_frame = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2RGB
        )

        mp_image = mp.Image(
            image_format=mp.ImageFormat.SRGB,
            data=rgb_frame
        )

        result = self.landmarker.detect(
            mp_image
        )

        if len(result.face_landmarks) == 0:

            return FaceData(
                face_detected=False,
                bbox=None,
                landmarks=None,
                face_crop=None,
                nose_point=None,
                left_eye=None,
                right_eye=None
            )

        landmarks = result.face_landmarks[0]

        points = []

        for lm in landmarks:

            x = int(lm.x * w)
            y = int(lm.y * h)

            points.append((x, y))

        xs = [p[0] for p in points]
        ys = [p[1] for p in points]

        padding = 50

        x_min = max(0, min(xs) - padding)
        y_min = max(0, min(ys) - padding)

        x_max = min(w, max(xs) + padding)
        y_max = min(h, max(ys) + padding)
        bbox = (
            x_min,
            y_min,
            x_max,
            y_max
        )

        face_crop = frame[
            y_min:y_max,
            x_min:x_max
        ]

        nose_point = points[1]

        left_eye = points[33]

        right_eye = points[263]

        return FaceData(
            face_detected=True,
            bbox=bbox,
            landmarks=points,
            face_crop=face_crop,
            nose_point=nose_point,
            left_eye=left_eye,
            right_eye=right_eye
        )