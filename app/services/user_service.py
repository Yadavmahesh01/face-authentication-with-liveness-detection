from datetime import datetime
from typing import Dict, Any, Optional

from sqlalchemy.orm import Session

from app.core.security import (
    verify_password,
    create_access_token,
)
from app.repositories.login_session_repository import LoginSessionRepository
from app.repositories.security_audit_repository import SecurityAuditRepository
from app.repositories.user_repository import UserRepository


class UserService:

    def login(self, db: Session, user, password: str, ip_address: str) -> Dict[str, Any]:

        if not user:
            return {"success": False, "message": "User not found"}

        if not user.approved:
            return {"success": False, "message": "Account not yet approved by admin"}

        if not user.active:
            return {"success": False, "message": "Account is disabled"}

        # Lockout check
        if user.locked_until and user.locked_until > datetime.utcnow():
            return {"success": False, "message": "Account locked due to too many failed attempts"}

        # Password verification (always runs, regardless of lock state)
        if not verify_password(password, user.password_hash):
            repo = UserRepository(db)
            repo.record_failed_login(user.employee_id)
            db.refresh(user)
            audit_repo = SecurityAuditRepository(db)
            audit_repo.create_log(
                employee_id=user.employee_id,
                action="LOGIN_FAILED",
                ip_address=ip_address,
            )
            remaining = max(0, 5 - user.failed_attempts)
            if remaining > 0:
                return {
                    "success": False,
                    "message": f"Invalid password. {remaining} attempt(s) remaining",
                }
            return {"success": False, "message": "Account locked for 15 minutes"}

        # Admin can log in without face registration
        # Employees need face registered before they can authenticate
        if user.role == "employee" and not user.face_registered:
            repo = UserRepository(db)
            repo.reset_failed_login(user.employee_id)

            session_repo = LoginSessionRepository(db)
            login_session = session_repo.create_session(user.employee_id, ip_address)

            # Still issue a limited token so they can reach the enroll page
            token = create_access_token(
                {
                    "sub": user.employee_id,
                    "employee_id": user.employee_id,
                    "role": user.role,
                    "session_id": login_session.id,
                }
            )

            audit_repo = SecurityAuditRepository(db)
            audit_repo.create_log(
                employee_id=user.employee_id,
                action="LOGIN_SUCCESS",
                ip_address=ip_address,
            )

            return {
                "success": True,
                "token": token,
                "session_id": login_session.id,
                "role": user.role,
                "face_registered": False,
                "redirect": "/enroll",
            }

        # Reset failed attempts on successful login
        repo = UserRepository(db)
        repo.reset_failed_login(user.employee_id)

        session_repo = LoginSessionRepository(db)

        login_session = session_repo.create_session(

        user.employee_id,

        ip_address

)

        token = create_access_token(

    {

        "sub": user.employee_id,

        "role": user.role,

        "session_id": login_session.id

    }

)

        audit_repo = SecurityAuditRepository(db)
        audit_repo.create_log(
            employee_id=user.employee_id,
            action="LOGIN_SUCCESS",
            ip_address=ip_address,
        )

        redirect = "/admin" if user.role == "admin" else "/webcam-auth"

        return {
            "success": True,
            "token": token,
            "session_id": login_session.id,
            "role": user.role,
            "face_registered": user.face_registered,
            "redirect": redirect,
        }
