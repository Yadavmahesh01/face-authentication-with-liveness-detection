from datetime import datetime

from app.models.login_session import (
    LoginSession
)


class LoginSessionRepository:

    def __init__(
        self,
        db
    ):
        self.db = db

    def create_session(
        self,
        employee_id,
        ip_address
    ):

        session = LoginSession(

            employee_id=employee_id,

            login_time=datetime.utcnow(),

            status="ACTIVE",

            ip_address=ip_address
        )

        self.db.add(session)

        self.db.commit()

        self.db.refresh(session)

        return session

    def close_session(
        self,
        session_id
    ):

        session = (
            self.db.query(
                LoginSession
            )
            .filter(
                LoginSession.id
                ==
                session_id
            )
            .first()
        )

        if session:

            session.logout_time = (
                datetime.utcnow()
            )

            session.status = (
                "LOGOUT"
            )

            self.db.commit()

        return session

    def get_all_sessions(
        self
    ):

        return (
            self.db.query(
                LoginSession
            )
            .all()
        )