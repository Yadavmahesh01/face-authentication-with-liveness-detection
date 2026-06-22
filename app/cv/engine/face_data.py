from dataclasses import dataclass
from typing import Optional

import numpy as np


@dataclass
class FaceData:

    face_detected: bool

    bbox: Optional[tuple]

    landmarks: Optional[list]

    face_crop: Optional[np.ndarray]

    nose_point: Optional[tuple]

    left_eye: Optional[tuple]

    right_eye: Optional[tuple]

    yaw: float = 0.0

    pitch: float = 0.0

    roll: float = 0.0