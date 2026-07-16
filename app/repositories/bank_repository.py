from sqlalchemy.orm import Session

from app.models.bank_statement import BankStatement
from app.models.transaction import Transaction


class BankRepository:

    def __init__(
        self,
        db: Session
    ):

        self.db = db

    # ---------------------------------------------------
    # Save one bank statement
    # ---------------------------------------------------

    def create_statement(

        self,

        user_id: str,

        statement_json: dict,

        pdf_path: str

    ):

        statement = BankStatement(

            user_id=user_id,

            bank_name=statement_json.get(
                "bank_name"
            ),

            account_holder=statement_json.get(
                "account_holder"
            ),

            account_number=statement_json.get(
                "account_number"
            ),

            statement_period=statement_json.get(
                "statement_period"
            ),

            opening_balance=statement_json.get(
                "opening_balance",
                0
            ),

            closing_balance=statement_json.get(
                "closing_balance",
                0
            ),

            pdf_path=pdf_path

        )

        self.db.add(statement)

        self.db.commit()

        self.db.refresh(statement)

        return statement

    # ---------------------------------------------------
    # Save all transactions
    # ---------------------------------------------------

    def create_transactions(

        self,

        statement_id: int,

        transactions: list

    ):

        for item in transactions:

            txn = Transaction(

                statement_id=statement_id,

                transaction_date=item.get(
                    "date"
                ),

                description=item.get(
                    "description"
                ),

                debit=item.get(
                    "debit",
                    0
                ),

                credit=item.get(
                    "credit",
                    0
                ),

                balance=item.get(
                    "balance",
                    0
                ),

                category=item.get(
                    "category",
                    "Unknown"
                )

            )

            self.db.add(txn)

        self.db.commit()

    # ---------------------------------------------------
    # Dashboard
    # ---------------------------------------------------

    def get_statements(

        self,

        user_id: str

    ):

        return (

            self.db.query(

                BankStatement

            )

            .filter(

                BankStatement.user_id == user_id

            )

            .all()

        )

    # ---------------------------------------------------
    # Chatbot
    # ---------------------------------------------------

    def get_transactions(

        self,

        statement_id: int

    ):

        return (

            self.db.query(

                Transaction

            )

            .filter(

                Transaction.statement_id == statement_id

            )

            .all()

        )
    