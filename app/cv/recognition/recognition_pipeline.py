from app.cv.recognition.face_encoder import (
    FaceEncoder
)

from app.cv.recognition.matcher import (
    FaceMatcher
)


class RecognitionPipeline:

    def __init__(self):

        self.encoder = None

        self.matcher = None
    def get_encoder(self):

     if self.encoder is None:

        print("Loading Face Encoder...")

        self.encoder = FaceEncoder()

     return self.encoder


    def get_matcher(self):

     if self.matcher is None:

        self.matcher = FaceMatcher()

     return self.matcher
    def create_embedding(
        self,
        face_crop
    ):

        encoder = self.get_encoder()

        return encoder.encode(face_crop)

    def verify(
        self,
        stored_embedding,
        current_face
    ):

        encoder = self.get_encoder()

        current_embedding = encoder.encode( current_face)

        if current_embedding is None:

            return {
                "matched": False,
                "message": "No face encoding"
            }

        matcher = self.get_matcher()

        return matcher.match(
        stored_embedding,
        current_embedding
)