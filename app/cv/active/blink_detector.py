"""
blink_detector.py

Detects eye blinks using MediaPipe face landmark indices.

Eye Aspect Ratio (EAR) approach:
  EAR = (vertical_distance_1 + vertical_distance_2) / (2 * horizontal_distance)

  Normalising by the horizontal eye width makes EAR resolution-independent.
  A real blink produces EAR < ~0.20 regardless of frame resolution.

MediaPipe 478-landmark indices used:
  Left eye  horizontal: 33 (outer) ↔ 133 (inner)
  Left eye  vertical  : 159 (top)  ↔ 145 (bottom)
  Right eye horizontal: 362 (outer) ↔ 263 (inner)
  Right eye vertical  : 386 (top)  ↔ 374 (bottom)
"""

import math


class BlinkDetector:

    # EAR below this value → eye is closed
    # Calibrated for MediaPipe 478-point model at typical webcam distances
    EAR_THRESHOLD = 0.20

    @staticmethod
    def _dist(p1: tuple, p2: tuple) -> float:
        return math.dist(p1, p2)

    def _ear(self, landmarks: list) -> float:
        """Compute mean Eye Aspect Ratio for both eyes."""

        # Left eye
        l_top    = landmarks[159]
        l_bottom = landmarks[145]
        l_outer  = landmarks[33]
        l_inner  = landmarks[133]

        l_vert  = self._dist(l_top, l_bottom)
        l_horiz = self._dist(l_outer, l_inner)
        l_ear   = l_vert / (l_horiz + 1e-6)

        # Right eye
        r_top    = landmarks[386]
        r_bottom = landmarks[374]
        r_outer  = landmarks[362]
        r_inner  = landmarks[263]

        r_vert  = self._dist(r_top, r_bottom)
        r_horiz = self._dist(r_outer, r_inner)
        r_ear   = r_vert / (r_horiz + 1e-6)

        return (l_ear + r_ear) / 2.0

    def detect(self, landmarks: list) -> bool:
        """
        Return True if the eyes are closed (blink detected).

        Parameters
        ----------
        landmarks : list of (x, y) tuples in pixel space
        """
        ear = self._ear(landmarks)
        return ear < self.EAR_THRESHOLD
