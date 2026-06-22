import cv2
import numpy as np


class MotionAnalyzer:

    def __init__(self):

        self.previous_gray = None

    def calculate(self, frame):

        gray = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2GRAY
        )

        if self.previous_gray is None:

            self.previous_gray = gray

            return 0.0

        diff = cv2.absdiff(
            self.previous_gray,
            gray
        )

        score = float(
            np.mean(diff)
        )

        self.previous_gray = gray

        return score