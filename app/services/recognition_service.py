from pathlib import Path
from typing import Optional

import cv2
import numpy as np
from sqlalchemy.orm import Session

from app.core.config import settings
from app.cv.engine.face_analysis_engine import FaceAnalysisEngine
from app.cv.recognition.recognition_pipeline import RecognitionPipeline
from app.repositories.user_repository import UserRepository
from app.repositories.face_profile_repository import FaceProfileRepository


class RecognitionService:


    def __init__(self):

        print("REGISTER SERVICE STARTED")

        # Lazy loaded
        self.face_engine = None
        self.pipeline = None

        self.faces_dir = Path(settings.FACES_DIR)

        self.faces_dir.mkdir(

            parents=True,

            exist_ok=True

        )

        # ---------------------------------------------------------
    # Lazy Loading Helpers
    # ---------------------------------------------------------

    def get_face_engine(self):

        if self.face_engine is None:

            print("Loading FaceAnalysisEngine...")

            self.face_engine = FaceAnalysisEngine()

        return self.face_engine


    def get_pipeline(self):

        if self.pipeline is None:

            print("Loading RecognitionPipeline...")

            self.pipeline = RecognitionPipeline()

        return self.pipeline    

    # ----------------------------------------------------------------
    # Public methods
    # ----------------------------------------------------------------

    def compute_embedding(self, image_bytes: bytes) -> Optional[bytes]:
        """Compute face embedding bytes from raw image bytes."""
        image = np.frombuffer(image_bytes, np.uint8)
        frame = cv2.imdecode(image, cv2.IMREAD_COLOR)
        if frame is None:
            return None

        face_engine = self.get_face_engine()
        face_data = face_engine.analyze(frame)
        if not face_data.face_detected:
            return None

        pipeline = self.get_pipeline()
        embedding = pipeline.create_embedding(face_data.face_crop)
        if embedding is None:
            return None

        return embedding.astype(np.float32).tobytes()

    def register_face(self, db, user_id: str, image_bytes: bytes) -> dict:
        """Register face from enroll page (after login). Requires approval."""
        return self._save_face_embedding(db, user_id, image_bytes, require_approved=True)

    def register_face_unapproved(self, db, user_id: str, image_bytes: bytes) -> dict:
        """
        Register face during self-signup before admin approval.
        Skips the approved check so the embedding is stored immediately.
        """
        return self._save_face_embedding(db, user_id, image_bytes, require_approved=False)

    def verify_face(
    self,
    db: Session,
    user_id: str,
    image_bytes: bytes
) -> dict:

      user_repo = UserRepository(db)

      user = user_repo.get_by_employee_id(
        user_id
    )

      if (not user or not user.face_embedding):
        return {
            "success": False,
            "message": "No embedding found"
        }

      try:
          stored_embedding = np.frombuffer(
        user.face_embedding,
        dtype=np.float32
      )
      except (ValueError, TypeError) as e:
          return {
              "success": False,
              "message": f"Failed to load stored embedding: {str(e)}"
          }

      # Validate embedding shape and size
      EXPECTED_EMBEDDING_SIZE = 512  # Face embedding dimension
      if stored_embedding.size != EXPECTED_EMBEDDING_SIZE:
          return {
              "success": False,
              "message": f"Invalid embedding size: expected {EXPECTED_EMBEDDING_SIZE}, got {stored_embedding.size}"
          }

      if stored_embedding.dtype != np.float32:
          return {
              "success": False,
              "message": f"Invalid embedding dtype: expected float32, got {stored_embedding.dtype}"
          }

      if stored_embedding.size == 0:

         return {

        "success": False,

        "message": "Stored face embedding is invalid."

    }

      image = np.frombuffer(
        image_bytes,
        np.uint8
    )

      frame = cv2.imdecode(
        image,
        cv2.IMREAD_COLOR
    )

      if frame is None:
        return {
            "success": False,
            "message": "Could not decode image"
        }

      face_engine = self.get_face_engine()

      face_data = face_engine.analyze(frame)

      if not face_data.face_detected:
        return {
            "success": False,
            "message": "No face detected"
        }

      pipeline = self.get_pipeline()

      result = pipeline.verify(
        stored_embedding,
        face_data.face_crop
    )
      if result["matched"]:
        return {
        "success": True,

        "matched": True,

        "message":

        "Identity verified."
    } 
      return {

    "success": False,

    "matched": False,

    "message":

    "Face did not match."

}

    # ----------------------------------------------------------------
    # Internal helpers
    # ----------------------------------------------------------------

    def _save_face_embedding(
        self,
        db: Session,
        user_id: str,
        image_bytes: bytes,
        require_approved: bool = True,
    ) -> dict:
        print("SAVE FACE EMBEDDING")
        # Decode image
        image = np.frombuffer(image_bytes, np.uint8)
        frame = cv2.imdecode(image, cv2.IMREAD_COLOR)
        if frame is None:
            return {"success": False, "message": "Could not decode image"}

        # Detect face
        face_engine = self.get_face_engine()

        face_data = face_engine.analyze(frame)
        if not face_data.face_detected:
            return {"success": False, "message": "No face detected in the photo"}

        # User checks
        user_repo = UserRepository(db)
        user = user_repo.get_by_employee_id(user_id)
        if not user:
            return {"success": False, "message": "Employee not found"}

        if require_approved and not user.approved:
            return {"success": False, "message": "Employee not approved"}

        # Extract embedding FIRST (before saving image or committing)
        pipeline = self.get_pipeline()
        embedding = pipeline.create_embedding(face_data.face_crop)

        if embedding is None:
            return {
                "success": False,
                "message": "Face encoding failed — ensure your face is clearly visible"
            }

        print(type(embedding))
        print(embedding.shape)
        print(embedding.dtype)

        # Save image and check return value
        image_path = self.faces_dir / f"{user_id}.jpg"
        success = cv2.imwrite(str(image_path), frame)
        if not success:
            return {
                "success": False,
                "message": "Failed to save face image (disk full or permission denied)"
            }

        # Update user and commit in single transaction with error handling
        try:
            user.image_path = str(image_path)
            user.face_embedding = embedding.astype(np.float32).tobytes()
            if require_approved:
                user.face_registered = True
            db.commit()
        except Exception as e:
            db.rollback()
            return {
                "success": False,
                "message": f"Database error: {str(e)}"
            }

        return {
            "success": True,
            "message": "Face registered successfully."
        }
