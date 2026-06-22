from sqlalchemy.orm import Session
from app.models.auth_log import AuthLog
from datetime import datetime

class AuthRepository:
    def __init__(self, db: Session):
        self.db = db

    def create_log(self, user_id: str, result: str, reason: str = None) -> AuthLog:
        log = AuthLog(
            user_id=user_id,
            time=datetime.utcnow(),
            result=result,
            reason=reason
        )
        self.db.add(log)
        self.db.commit()
        self.db.refresh(log)
        return log
