"""
nod_detector.py

Detects head nods (downward movement) using nose displacement.

Normalisation: displacement is a fraction of the inter-eye distance in
the reference frame.  Threshold 0.20 (20 %) is resolution-independent.

A nod moves the nose DOWNWARD → current_nose[1] > start_nose[1] in
standard image coordinates (y increases downward).
"""

import math


class NodDetector:

    NOD_THRESHOLD = 0.20   # 20 % of inter-eye distance

    @staticmethod
    def _inter_eye(start_left_eye, start_right_eye) -> float:
        if start_left_eye and start_right_eye:
            return max(math.dist(start_left_eye, start_right_eye), 1.0)
        return 80.0

    def nod(
        self,
        start_nose: tuple,
        current_nose: tuple,
        start_left_eye: tuple = None,
        start_right_eye: tuple = None,
    ) -> bool:
        """
        Return True if nose moved downward beyond the threshold.
        """
        if start_nose is None or current_nose is None:
            return False
        eye_dist = self._inter_eye(start_left_eye, start_right_eye)
        shift = current_nose[1] - start_nose[1]   # positive = moved down
        return shift / eye_dist > self.NOD_THRESHOLD
