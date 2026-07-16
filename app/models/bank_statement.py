from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    ForeignKey,
    DateTime
)

from sqlalchemy.orm import relationship

from datetime import datetime

from app.core.database import Base


class BankStatement(Base):

    __tablename__ = "bank_statements"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    user_id = Column(
        String,
        ForeignKey("users.employee_id")
    )

    bank_name = Column(
        String
    )

    account_holder = Column(
        String
    )

    account_number = Column(
        String
    )

    statement_period = Column(
        String
    )

    opening_balance = Column(
        Float
    )

    closing_balance = Column(
        Float
    )

    pdf_path = Column(
        String
    )

    created_at = Column(
        DateTime,
        default=datetime.utcnow
    )

    transactions = relationship(

        "Transaction",

        back_populates="statement",

        cascade="all, delete-orphan"

    )