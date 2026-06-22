from fastapi import APIRouter
from fastapi import Depends,Request

from sqlalchemy.orm import Session

from app.core.database import get_db

from app.repositories.user_repository import (
    UserRepository
)

from app.repositories.login_session_repository import (
    LoginSessionRepository
)
from app.repositories.security_audit_repository import (
    SecurityAuditRepository
)

from app.services.user_service import (
    UserService
)

router = APIRouter()

service = UserService()



@router.post("/login")
def login(

    employee_id: str,

    password: str,

    request: Request,

    db: Session = Depends(get_db)

):
    repo = UserRepository(db)
    ip_address = (
    request.client.host
)
    user = (
        repo.authenticate_user(
            employee_id
        )
    )

    return service.login(

    db,

    user,

    password,

    ip_address

)
@router.post("/logout")
def logout(

    session_id: int,

    db: Session = Depends(get_db)

):

    repo = (
        LoginSessionRepository(
            db
        )
    )

    session = (
        repo.close_session(
            session_id
        )
    )

    if session is None:

        return {
            "success": False
        }

    audit_repo = (
        SecurityAuditRepository(
            db
        )
    )

    audit_repo.create_log(

        employee_id=session.employee_id,

        action="LOGOUT",

        ip_address=session.ip_address
    )

    return {
        "success": True
    }