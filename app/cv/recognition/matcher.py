import face_recognition


class FaceMatcher:

    def match(
        self,
        known_embedding,
        current_embedding,
        threshold=0.6
    ):

        distance = (
            face_recognition.face_distance(
                [known_embedding],
                current_embedding
            )[0]
        )

        matched = bool(
            distance < threshold
        )

        return {
            "matched": matched,
            "distance": float(
                distance
            )
        }