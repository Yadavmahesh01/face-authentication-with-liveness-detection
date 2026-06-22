"""
head_turn_detector.py

Detects head turns (TURN_LEFT / TURN_RIGHT) using nose displacement.

Normalisation: displacement is expressed as a fraction of the inter-eye
distance captured in the reference (start) frame.  This makes detection
resolution-independent: a 20 % nose shift triggers the challenge whether
the face is 100 px or 300 px wide on screen.

Threshold: 0.20  → nose moved 20 % of inter-eye distance sideways.
Typical inter-eye distance for a face filling ~1/4 of a 640-wide frame
is ~80–120 px, so 20 % ≈ 16–24 px.  Raw pixel threshold of 70 was
calibrated for a desktop 640-wide frame; this normalised version is more
robust.
"""

import math


class HeadTurnDetector:

    # Fraction of inter-eye distance that counts as a turn
    TURN_THRESHOLD = 0.20   # 20 %

    @staticmethod
    def _inter_eye(start_nose, start_left_eye, start_right_eye) -> float:
        """
        Return the inter-eye distance from the reference frame.
        Falls back to a sensible default if eye data is unavailable.
        """
        if start_left_eye and start_right_eye:
            return max(math.dist(start_left_eye, start_right_eye), 1.0)
        # Fallback: assume ~80 px (typical for 640-wide webcam)
        return 80.0

    def turn_left(
        self,
        start_nose: tuple,
        current_nose: tuple,
        start_left_eye: tuple = None,
        start_right_eye: tuple = None,
    ) -> bool:
        """
        Return True if nose moved leftward beyond the threshold.

        The nose moves LEFT in pixel space when the face turns LEFT
        (nose approaches the left edge of the frame).
        """
        if start_nose is None or current_nose is None:
            return False
        eye_dist = self._inter_eye(start_nose, start_left_eye, start_right_eye)
        shift = start_nose[0] - current_nose[0]   # positive = moved left
        return shift / eye_dist > self.TURN_THRESHOLD

    def turn_right(
        self,
        start_nose: tuple,
        current_nose: tuple,
        start_left_eye: tuple = None,
        start_right_eye: tuple = None,
    ) -> bool:
        """
        Return True if nose moved rightward beyond the threshold.
        """
        if start_nose is None or current_nose is None:
            return False
        eye_dist = self._inter_eye(start_nose, start_left_eye, start_right_eye)
        shift = current_nose[0] - start_nose[0]   # positive = moved right
        return shift / eye_dist > self.TURN_THRESHOLD
