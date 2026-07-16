from sqlalchemy import Column, Integer, String, DateTime, Boolean, LargeBinary
from sqlalchemy.sql import func
from app.core.database import Base

class Application(Base):
    __tablename__ = "applications"
    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(String, unique=True, index=True, nullable=True)
    full_name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False)
    initial_deposit = Column(Integer, nullable=False, default=0)
    password_hash = Column(String, nullable=False)
    
    # KYC details
    date_of_birth = Column(DateTime, nullable=True)
    phone_number = Column(String, nullable=True)
    address = Column(String, nullable=True)
    government_id = Column(String, nullable=True)
    
    # Biometric face embedding
    face_embedding = Column(LargeBinary, nullable=True)
    
    status = Column(String, default="pending")  # pending / approved / rejected
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    approved_at = Column(DateTime(timezone=True), nullable=True)
