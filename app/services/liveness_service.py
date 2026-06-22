import cv2
import numpy as np
from app.cv.engine.face_analysis_engine import (
    FaceAnalysisEngine
)

from app.cv.passive.silent_face_detector import (
    SilentFaceDetector
)


class LivenessService:

    def __init__(self):

        self.face_engine = (
            FaceAnalysisEngine()
        )

        self.passive_detector = (
            SilentFaceDetector()
        )

    def verify_passive(
        self,
        image_bytes: bytes
    ):

        image = np.frombuffer(
            image_bytes,
            np.uint8
        )

        frame = cv2.imdecode(
            image,
            cv2.IMREAD_COLOR
        )

        face_data = (
            self.face_engine.analyze(
                frame
            )
        )

        if not face_data.face_detected:

            return {
                "success": False,
                "message": "No face detected"
            }

        result = (
            self.passive_detector.predict(
                face_data.face_crop
            )
        )

        return {
            "success": True,
            "is_real": result["is_real"],
            "label": result["label"],
            "confidence": result["confidence"]
        }
    def verify_active(
    self,
    challenge,
    image_bytes
):

       
        image = np.frombuffer(
        image_bytes,
        np.uint8
    )

        frame = cv2.imdecode(
        image,
        cv2.IMREAD_COLOR
    )

        face_data = (
        self.face_engine.analyze(
            frame
        )
    )

        if not face_data.face_detected:
            return {
            "verified": False,
            "message": "No face detected"
        }

        from app.cv.active.active_pipeline import (
        ActivePipeline
    )

        pipeline = ActivePipeline()

        verified = (
        pipeline.verify(
            challenge,
            face_data
        )
    )

        return {
        "verified": verified
    }