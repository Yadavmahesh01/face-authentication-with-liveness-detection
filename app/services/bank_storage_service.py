from sqlalchemy.orm import Session

from app.repositories.bank_repository import BankRepository


class BankStorageService:

    def save_statement(

        self,

        db: Session,

        user_id: str,

        statement_json: dict,

        pdf_path: str

    ):

        repo = BankRepository(db)

        # -----------------------------
        # Save Statement
        # -----------------------------

        statement = repo.create_statement(

            user_id=user_id,

            statement_json=statement_json,

            pdf_path=pdf_path

        )

        # -----------------------------
        # Save Transactions
        # -----------------------------

        repo.create_transactions(

            statement.id,

            statement_json.get(

                "transactions",

                []

            )

        )

        return statement
    
    def get_user_statements(

    self,

    db,

    user_id

):

       repo = BankRepository(db)

       return repo.get_statements(user_id)
   