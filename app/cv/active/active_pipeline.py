from app.cv.active.blink_detector import (
    BlinkDetector
)

from app.cv.active.head_turn_detector import (
    HeadTurnDetector
)

from app.cv.active.nod_detector import (
    NodDetector
)

from app.cv.active.smile_detector import (
    SmileDetector
)


class ActivePipeline:

    def __init__(self):

        self.blink_detector = (
            BlinkDetector()
        )

        self.turn_detector = (
            HeadTurnDetector()
        )

        self.nod_detector = (
            NodDetector()
        )

        self.smile_detector = (
            SmileDetector()
        )

    def verify(
        self,
        challenge,
        face_data,
        start_nose=None
    ):

        #
        # BLINK
        #

        if challenge == "BLINK":

            return self.blink_detector.detect(
                face_data.landmarks
            )

        #
        # SMILE
        #

        if challenge == "SMILE":

            return self.smile_detector.detect(
                face_data.landmarks
            )

        #
        # TURN LEFT
        #

        if challenge == "TURN_LEFT":

            return self.turn_detector.turn_left(
                start_nose,
                face_data.nose_point
            )

        #
        # TURN RIGHT
        #

        if challenge == "TURN_RIGHT":

            return self.turn_detector.turn_right(
                start_nose,
                face_data.nose_point
            )

        #
        # NOD
        #

        if challenge == "NOD":

            return self.nod_detector.nod(
                start_nose,
                face_data.nose_point
            )

        return False