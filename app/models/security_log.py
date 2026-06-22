from sqlalchemy import (
    Column,
    Integer,
    String,
    DateTime
)

from datetime import datetime

from app.core.database import Base


class SecurityLog(Base):

    __tablename__ = "security_logs"

    id = Column(
        Integer,
        primary_key=True
    )

    employee_id = Column(
        String
    )

    action = Column(
        String
    )

    ip_address = Column(
        String
    )

    created_at = Column(
        DateTime,
        default=datetime.utcnow
    )