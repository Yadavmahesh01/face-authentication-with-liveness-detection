from pathlib import Path

import cv2
import numpy as np

from app.cv.engine.face_analysis_engine import (
    FaceAnalysisEngine
)

from app.cv.recognition.recognition_pipeline import (
    RecognitionPipeline
)

from app.repositories.user_repository import (
    UserRepository
)

from app.repositories.face_profile_repository import (
    FaceProfileRepository
)


class RecognitionService:

    def __init__(self):

        self.face_engine = (
            FaceAnalysisEngine()
        )
        print("REGISTER SERVICE STARTED")
        self.pipeline = (
            RecognitionPipeline()
        )

        self.embeddings_dir = (
            Path(
                "storage/embeddings/faces"
            )
        )

        self.embeddings_dir.mkdir(
            parents=True,
            exist_ok=True
        )

    def register_face(
    self,
    db,
    user_id: str,
    image_bytes: bytes
):
     print("STEP 1")

     image = np.frombuffer(
        image_bytes,
        np.uint8
    )

     print("STEP 2")

     frame = cv2.imdecode(
        image,
        cv2.IMREAD_COLOR
    )

     print("STEP 3")

     face_data = self.face_engine.analyze(
        frame
    )

     print("STEP 4")

     if not face_data.face_detected:
        print("NO FACE")
        return {
            "success": False,
            "message": "No face detected"
        }
     user_repo = UserRepository(db)

     user = user_repo.get_by_employee_id(user_id)

     if not user:

        return {
        "success": False,
        "message": "Employee Not Found"
    }

     if not user.approved:

         return {
        "success": False,
        "message": "Employee Not Approved"
    }
     embedding = self.pipeline.create_embedding(
        face_data.face_crop
    )

     print("STEP 5")

     if embedding is None:
        print("EMBEDDING FAILED")
        return {
            "success": False,
            "message": "Encoding failed"
        }

     print("STEP 6")

     # Check existing slots and store cyclic rollover
     path_1 = self.embeddings_dir / f"{user_id}_1.npy"
     path_2 = self.embeddings_dir / f"{user_id}_2.npy"
     path_3 = self.embeddings_dir / f"{user_id}_3.npy"
     old_path = self.embeddings_dir / f"{user_id}.npy"

     if old_path.exists():
         if not path_1.exists():
             old_path.rename(path_1)
         else:
             old_path.unlink()

     if not path_1.exists():
         save_path = path_1
     elif not path_2.exists():
         save_path = path_2
     elif not path_3.exists():
         save_path = path_3
     else:
         if path_1.exists():
             path_1.unlink()
         path_2.rename(path_1)
         path_3.rename(path_2)
         save_path = path_3

     np.save(
         save_path,
         embedding
     )

     face_repo = FaceProfileRepository(db)

     existing_profile = (
     face_repo.get_by_employee_id(
        user_id
    )
)

     if existing_profile:

       face_repo.update_path(

        user_id,

        str(save_path)
    )

     else:

       face_repo.create(

        employee_id=user_id,

        embedding_path=str(save_path)
    )
     user_repo.mark_face_registered(
    user_id
)
     print("STEP 7")

     return {
        "success": True
    }
    def verify_face(
        self,
        user_id: str,
        image_bytes: bytes
    ):

        embeddings = []
        old_path = self.embeddings_dir / f"{user_id}.npy"
        if old_path.exists():
            embeddings.append(np.load(old_path))

        for i in (1, 2, 3):
            path = self.embeddings_dir / f"{user_id}_{i}.npy"
            if path.exists():
                embeddings.append(np.load(path))

        if not embeddings:
            return {
                "success": False,
                "message": "User embedding not found"
            }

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

        matched = False
        min_distance = float('inf')
        best_result = {"matched": False, "distance": 1.0}

        for stored_emb in embeddings:
            res = self.pipeline.verify(
                stored_emb,
                face_data.face_crop
            )
            if res.get("matched", False):
                matched = True
            dist = res.get("distance", 1.0)
            if dist < min_distance:
                min_distance = dist
                best_result = res

        return {
            "success": True,
            **best_result
        }