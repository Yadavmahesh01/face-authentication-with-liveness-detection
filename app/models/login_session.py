from sqlalchemy import (
    Column,
    Integer,
    String,
    DateTime
)

from datetime import datetime

from app.core.database import Base


class LoginSession(Base):

    __tablename__ = "login_sessions"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    employee_id = Column(
        String,
        index=True
    )

    login_time = Column(
        DateTime,
        default=datetime.utcnow
    )

    logout_time = Column(
        DateTime,
        nullable=True
    )

    status = Column(
        String
    )

    ip_address = Column(
        String,
        nullable=True
    )