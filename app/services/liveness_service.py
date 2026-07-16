import cv2
import numpy as np
from typing import Optional, Dict, Any

from app.cv.engine.face_analysis_engine import (
    FaceAnalysisEngine
)

from app.cv.passive.silent_face_detector import (
    SilentFaceDetector
)


class LivenessService:

    def __init__(self):

        self.face_engine = None

        self.passive_detector = None

        self.active_pipeline = None


    def get_face_engine(self) -> FaceAnalysisEngine:

     if self.face_engine is None:

        print("Loading FaceAnalysisEngine...")

        self.face_engine = FaceAnalysisEngine()

     return self.face_engine


    def get_passive_detector(self) -> SilentFaceDetector:

     if self.passive_detector is None:

        print("Loading SilentFaceDetector...")

        self.passive_detector = SilentFaceDetector()

     return self.passive_detector


    def get_active_pipeline(self):

     if self.active_pipeline is None:

        print("Loading ActivePipeline...")

        from app.cv.active.active_pipeline import ActivePipeline

        self.active_pipeline = ActivePipeline()

     return self.active_pipeline    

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

        face_engine = self.get_face_engine()

        face_data = face_engine.analyze(frame)

        if not face_data.face_detected:

            return {
                "success": False,
                "message": "No face detected"
            }

        detector = self.get_passive_detector()

        result = detector.predict(face_data.face_crop)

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

        face_engine = self.get_face_engine()

        face_data = face_engine.analyze(frame)

        if not face_data.face_detected:
            return {
            "verified": False,
            "message": "No face detected"
        }

        pipeline = self.get_active_pipeline()

        verified = (
        pipeline.verify(
            challenge,
            face_data
        )
    )

        return {
        "verified": verified
    }