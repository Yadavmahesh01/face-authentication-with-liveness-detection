from app.pipeline.base_stage import BaseStage
from app.pipeline.context import PipelineContext
import cv2
import numpy as np
from pathlib import Path
from app.core.config import settings

class PassiveStage(BaseStage):
    def __init__(self, face_engine, passive_detector):
        self.face_engine = face_engine
        self.passive_detector = passive_detector

    def execute(self, context: PipelineContext) -> bool:
        if not context.image_bytes:
            context.metadata = {"error": "No image bytes provided"}
            return False

        # Decode image
        image_np = np.frombuffer(context.image_bytes, np.uint8)
        frame = cv2.imdecode(image_np, cv2.IMREAD_COLOR)
        if frame is None:
            context.metadata = {"error": "Failed to decode image"}
            return False

        # Analyze face
        face_data = self.face_engine.analyze(frame)
        if not face_data.face_detected:
            context.metadata = {"error": "No face detected"}
            return False

        # Save face_data to context so other stages can reuse it
        context.face_data = face_data

        # Run silent face detector
        result = self.passive_detector.predict(face_data.face_crop)
        
        # We can store details in context metadata
        context.metadata = {
            "passive_liveness": {
                "is_real": bool(result["is_real"]),
                "label": result["label"],
                "confidence": float(result["confidence"])
            }
        }

        if result["is_real"]:
            context.passive_verified = True
            return True
        
        context.passive_verified = False
        return False


class ActiveStage(BaseStage):
    def __init__(self, active_pipeline):
        self.active_pipeline = active_pipeline

    def execute(self, context: PipelineContext) -> bool:
        if not context.face_data:
            context.metadata = {"error": "No face data available for active check"}
            return False

        if not context.challenge:
            context.metadata = {"error": "No active challenge provided"}
            return False

        # Verify active challenge
        verified = self.active_pipeline.verify(context.challenge, context.face_data)
        
        if context.metadata is None:
            context.metadata = {}
        context.metadata["active_liveness"] = {
            "challenge": context.challenge,
            "verified": bool(verified)
        }

        if verified:
            context.active_verified = True
            return True
        
        context.active_verified = False
        return False


class RecognitionStage(BaseStage):
    def __init__(self, recognition_pipeline):
        self.recognition_pipeline = recognition_pipeline
        self.embeddings_dir = Path(settings.EMBEDDINGS_DIR)

    def execute(self, context: PipelineContext) -> bool:
        if not context.face_data:
            context.metadata = {"error": "No face data available for recognition"}
            return False

        if not context.user_id:
            context.metadata = {"error": "No user ID provided"}
            return False

        # Generate embedding
        embedding = self.recognition_pipeline.create_embedding(context.face_data.face_crop)
        if embedding is None:
            context.metadata = {"error": "Failed to create face encoding"}
            return False

        # Load all stored embeddings for this user
        user_id = context.user_id
        embeddings = []
        
        # Support old format user_id.npy
        old_path = self.embeddings_dir / f"{user_id}.npy"
        if old_path.exists():
            embeddings.append(np.load(old_path))
            
        # Support multiple embeddings user_id_1.npy, user_id_2.npy, user_id_3.npy
        for i in (1, 2, 3):
            path = self.embeddings_dir / f"{user_id}_{i}.npy"
            if path.exists():
                embeddings.append(np.load(path))

        if not embeddings:
            context.metadata = {"error": f"No registered templates found for user {user_id}"}
            return False

        # Compare embedding against all registered templates
        matched = False
        min_distance = float('inf')
        for stored_emb in embeddings:
            res = self.recognition_pipeline.verify(stored_emb, context.face_data.face_crop)
            if res.get("matched", False):
                matched = True
            dist = res.get("distance", float('inf'))
            if dist < min_distance:
                min_distance = dist

        if context.metadata is None:
            context.metadata = {}
        context.metadata["recognition"] = {
            "matched": bool(matched),
            "distance": float(min_distance)
        }

        if matched:
            context.recognition_verified = True
            return True

        context.recognition_verified = False
        return False
