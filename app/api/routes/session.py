from fastapi import APIRouter
from fastapi import Depends

from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import admin_required

from app.repositories.login_session_repository import (
    LoginSessionRepository
)

router = APIRouter()


@router.get("/all")
def get_all_sessions(

    admin=Depends(admin_required),

    db: Session = Depends(get_db)

):

    repo = LoginSessionRepository(
        db
    )

    sessions = repo.get_all_sessions()

    data = []

    for session in sessions:

        data.append({

            "id": session.id,

            "employee_id":
            session.employee_id,

            "login_time":
            session.login_time,

            "logout_time":
            session.logout_time,

            "status":
            session.status,

            "ip_address":
            session.ip_address
        })

    return data
