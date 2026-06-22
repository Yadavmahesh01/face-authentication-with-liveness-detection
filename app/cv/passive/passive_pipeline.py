from app.cv.passive.silent_face_detector import (
    SilentFaceDetector
)


class PassivePipeline:

    def __init__(self):

        self.detector = (
            SilentFaceDetector()
        )

    def verify(
        self,
        face_crop
    ):

        return self.detector.predict(
            face_crop
        )