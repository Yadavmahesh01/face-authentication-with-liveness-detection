from sqlalchemy import Column, Integer, String, DateTime
from datetime import datetime
from app.core.database import Base

class AuthLog(Base):
    __tablename__ = "auth_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, index=True)
    time = Column(DateTime, default=datetime.utcnow)
    result = Column(String)  # e.g., "SUCCESS" or "FAILED"
    reason = Column(String, nullable=True)  # e.g., "Passive Liveness Failed", "Active Liveness Failed", "Recognition Failed"
