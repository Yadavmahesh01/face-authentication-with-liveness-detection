# tests/check_faces.py

from app.core.database import SessionLocal
from app.models.face_profile import FaceProfile

db = SessionLocal()

profiles = db.query(
    FaceProfile
).all()

for p in profiles:

    print(
        p.employee_id,
        p.embedding_path
    )