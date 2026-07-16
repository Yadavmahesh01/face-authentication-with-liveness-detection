from sqlalchemy import (
    Column,
    Integer,
    String,
    Boolean,
    DateTime
)

from datetime import datetime

from app.core.database import Base

from sqlalchemy import LargeBinary

class User(Base):

    __tablename__ = "users"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    employee_id = Column(
        String,
        unique=True,
        nullable=False
    )

    full_name = Column(
        String,
        nullable=False
    )

    email = Column(
        String,
        unique=True,
        nullable=False
    )

    password_hash = Column(
        String,
        nullable=False
    )

    role = Column(
        String,
        default="employee"
    )

    approved = Column(
        Boolean,
        default=False
    )

    active = Column(
        Boolean,
        default=False
    )

    face_registered = Column(
        Boolean,
        default=False
    )
    image_path = Column(
        String,
        nullable=True
    )

    face_embedding = Column(
    LargeBinary,
    nullable=True
)
    failed_attempts = Column(
        Integer,
        default=0
    )

    locked_until = Column(
        DateTime,
        nullable=True
    )

    created_at = Column(
        DateTime,
        default=datetime.utcnow
    )

    # Banking Fields
    account_number = Column(
        String,
        unique=True,
        nullable=True  # Generated after approval
    )
    
    customer_id = Column(
        String,
        unique=True,
        nullable=True  # Generated after approval
    )
    
    account_type = Column(
        String,
        default="checking"  # checking, savings
    )
    
    # KYC Fields
    date_of_birth = Column(
        DateTime,
        nullable=True
    )
    
    phone_number = Column(
        String,
        nullable=True
    )
    
    address = Column(
        String,
        nullable=True
    )
    
    government_id = Column(
        String,
        nullable=True
    )
    
    initial_deposit = Column(
        Integer,  # Amount in cents
        default=0
    )