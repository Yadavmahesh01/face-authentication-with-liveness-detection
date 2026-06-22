"""
smile_detector.py

Detects smiles using MediaPipe face landmark indices.

Approach: mouth width / inter-eye distance ratio.
  - Neutral face : ratio ≈ 0.40–0.50
  - Smiling      : ratio > 0.55 (corners pull wider)

Resolution-independent because both distances scale together.

MediaPipe 478-landmark indices used:
  Mouth corners : 61 (left) ↔ 291 (right)
  Eye corners   : 33 (left outer) ↔ 263 (right outer)
"""

import math


class SmileDetector:

    # Mouth-width / inter-eye-distance above this value → smiling
    SMILE_RATIO_THRESHOLD = 0.50   # lowered from 0.55 for better sensitivity

    @staticmethod
    def _dist(p1: tuple, p2: tuple) -> float:
        return math.dist(p1, p2)

    def detect(self, landmarks: list) -> bool:
        """
        Return True if a smile is detected.

        Parameters
        ----------
        landmarks : list of (x, y) tuples in pixel space
        """
        left_corner  = landmarks[61]
        right_corner = landmarks[291]
        left_eye     = landmarks[33]
        right_eye    = landmarks[263]

        mouth_width  = self._dist(left_corner, right_corner)
        eye_distance = self._dist(left_eye, right_eye)

        if eye_distance < 1e-6:
            return False

        ratio = mouth_width / eye_distance
        return ratio > self.SMILE_RATIO_THRESHOLD
