from sqlalchemy import (

    Column,

    Integer,

    Float,

    String,

    ForeignKey

)

from sqlalchemy.orm import relationship

from app.core.database import Base


class Transaction(Base):

    __tablename__ = "transactions"

    id = Column(

        Integer,

        primary_key=True,

        index=True

    )

    statement_id = Column(

        Integer,

        ForeignKey("bank_statements.id")

    )

    transaction_date = Column(

        String

    )

    description = Column(

        String

    )

    debit = Column(

        Float

    )

    credit = Column(

        Float

    )

    balance = Column(

        Float

    )

    category = Column(

        String,

        default="Unknown"

    )

    statement = relationship(

        "BankStatement",

        back_populates="transactions"

    )