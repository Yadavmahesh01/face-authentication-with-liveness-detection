from app.cv.recognition.face_encoder import (
    FaceEncoder
)

from app.cv.recognition.matcher import (
    FaceMatcher
)


class RecognitionPipeline:

    def __init__(self):

        self.encoder = (
            FaceEncoder()
        )

        self.matcher = (
            FaceMatcher()
        )

    def create_embedding(
        self,
        face_crop
    ):

        return self.encoder.encode(
            face_crop
        )

    def verify(
        self,
        stored_embedding,
        current_face
    ):

        current_embedding = (
            self.encoder.encode(
                current_face
            )
        )

        if current_embedding is None:

            return {
                "matched": False,
                "message": "No face encoding"
            }

        return self.matcher.match(
            stored_embedding,
            current_embedding
        )