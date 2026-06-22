from sqlalchemy import (
    Column,
    Integer,
    String,
    DateTime
)

from datetime import datetime

from app.core.database import Base


class FaceProfile(Base):

    __tablename__ = "face_profiles"

    id = Column(
        Integer,
        primary_key=True
    )

    employee_id = Column(
        String,
        unique=True
    )

    embedding_path = Column(
        String
    )

    registered_at = Column(
        DateTime,
        default=datetime.utcnow
    )