import face_recognition
import numpy as np


class FaceEncoder:

    def encode(
        self,
        face_crop: np.ndarray
    ):

        rgb = np.ascontiguousarray(face_crop[:, :, ::-1])

        encodings = (
            face_recognition.face_encodings(
                rgb
            )
        )

        if len(encodings) == 0:

            return None

        return encodings[0]