import cv2


class TextureAnalyzer:

    def calculate(
        self,
        face_crop
    ):

        gray = cv2.cvtColor(
            face_crop,
            cv2.COLOR_BGR2GRAY
        )

        score = cv2.Laplacian(
            gray,
            cv2.CV_64F
        ).var()

        return float(score)