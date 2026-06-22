"""
frame_active_verifier.py

Verifies active liveness challenges using a history of FaceData objects
accumulated in the WebSocket session's rolling frame buffer.

Challenge rules
---------------
BLINK      – at least 3 frames with normalised EAR below threshold
SMILE      – at least 8 frames with mouth-width/eye-distance ratio above threshold
TURN_LEFT  – at least 1 frame where nose shifted > 20 % of inter-eye dist to the left
TURN_RIGHT – at least 1 frame where nose shifted > 20 % of inter-eye dist to the right
NOD        – at least 1 frame where nose shifted > 20 % of inter-eye dist downward

All spatial thresholds are normalised by inter-eye distance so they work
at any webcam resolution or face distance.
"""

from app.cv.active.blink_detector import BlinkDetector
from app.cv.active.smile_detector import SmileDetector
from app.cv.active.head_turn_detector import HeadTurnDetector
from app.cv.active.nod_detector import NodDetector


class FrameActiveVerifier:

    BLINK_REQUIRED = 3   # consecutive-ish blink frames in the buffer
    SMILE_REQUIRED = 8   # frames with a detectable smile

    def __init__(self):
        self.blink_detector = BlinkDetector()
        self.smile_detector = SmileDetector()
        self.turn_detector  = HeadTurnDetector()
        self.nod_detector   = NodDetector()

    # ------------------------------------------------------------------
    # Public entry point
    # ------------------------------------------------------------------

    def verify(
        self,
        challenge: str,
        face_history: list,     # list[FaceData], oldest first
        start_nose: tuple,      # nose_point when challenge began
        start_left_eye: tuple = None,
        start_right_eye: tuple = None,
    ) -> bool:
        """
        Scan the face history and return True if the challenge is satisfied.

        face_history     – FaceData objects collected since this challenge started
        start_nose       – nose position at challenge start (reference)
        start_left_eye   – left eye position at challenge start (for normalisation)
        start_right_eye  – right eye position at challenge start
        """
        if not face_history:
            return False

        if challenge == "BLINK":
            return self._verify_blink(face_history)

        if challenge == "SMILE":
            return self._verify_smile(face_history)

        if challenge == "TURN_LEFT":
            return self._verify_turn(
                face_history, start_nose, start_left_eye, start_right_eye,
                direction="left"
            )

        if challenge == "TURN_RIGHT":
            return self._verify_turn(
                face_history, start_nose, start_left_eye, start_right_eye,
                direction="right"
            )

        if challenge == "NOD":
            return self._verify_nod(
                face_history, start_nose, start_left_eye, start_right_eye
            )

        return False

    # ------------------------------------------------------------------
    # BLINK
    # ------------------------------------------------------------------

    def _verify_blink(self, history: list) -> bool:
        closed_frames = 0
        for fd in history:
            if fd.landmarks and self.blink_detector.detect(fd.landmarks):
                closed_frames += 1
                if closed_frames >= self.BLINK_REQUIRED:
                    return True
            # Reset if eyes open again – require consecutive frames
            # (prevents stray detection; comment out if too strict)
            # else:
            #     closed_frames = 0
        return False

    # ------------------------------------------------------------------
    # SMILE
    # ------------------------------------------------------------------

    def _verify_smile(self, history: list) -> bool:
        smile_frames = 0
        for fd in history:
            if fd.landmarks and self.smile_detector.detect(fd.landmarks):
                smile_frames += 1
                if smile_frames >= self.SMILE_REQUIRED:
                    return True
        return False

    # ------------------------------------------------------------------
    # TURN LEFT / RIGHT
    # ------------------------------------------------------------------

    def _verify_turn(
        self,
        history: list,
        start_nose: tuple,
        start_left_eye: tuple,
        start_right_eye: tuple,
        direction: str,
    ) -> bool:
        if start_nose is None:
            return False

        for fd in history:
            if fd.nose_point is None:
                continue
            if direction == "left":
                if self.turn_detector.turn_left(
                    start_nose,
                    fd.nose_point,
                    start_left_eye,
                    start_right_eye,
                ):
                    return True
            else:
                if self.turn_detector.turn_right(
                    start_nose,
                    fd.nose_point,
                    start_left_eye,
                    start_right_eye,
                ):
                    return True
        return False

    # ------------------------------------------------------------------
    # NOD
    # ------------------------------------------------------------------

    def _verify_nod(
        self,
        history: list,
        start_nose: tuple,
        start_left_eye: tuple,
        start_right_eye: tuple,
    ) -> bool:
        if start_nose is None:
            return False

        for fd in history:
            if fd.nose_point and self.nod_detector.nod(
                start_nose,
                fd.nose_point,
                start_left_eye,
                start_right_eye,
            ):
                return True
        return False
