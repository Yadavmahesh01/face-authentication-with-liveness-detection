from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import admin_required
from app.models.auth_log import AuthLog
from app.models.face_profile import FaceProfile
from app.models.login_session import LoginSession
from app.models.security_audit import SecurityAudit
from app.models.user import User

router = APIRouter()


@router.get("/summary")
def dashboard_summary(
    admin=Depends(admin_required),
    db: Session = Depends(get_db),
):
    total_users = db.query(User).filter(User.role != "admin").count()
    approved    = db.query(User).filter(User.approved == True, User.role != "admin").count()
    active      = db.query(User).filter(User.active == True, User.role != "admin").count()
    faces       = db.query(FaceProfile).count()
    success_auth = db.query(AuthLog).filter(AuthLog.result == "SUCCESS").count()
    failed_auth  = db.query(AuthLog).filter(AuthLog.result == "FAILED").count()
    active_sess  = db.query(LoginSession).filter(LoginSession.status == "ACTIVE").count()

    return {
        "total_users":       total_users,
        "approved_users":    approved,
        "active_users":      active,
        "face_registered":   faces,
        "successful_logins": success_auth,
        "failed_logins":     failed_auth,
        "active_sessions":   active_sess,
    }


@router.get("/recent-logins")
def recent_logins(
    admin=Depends(admin_required),
    db: Session = Depends(get_db),
):
    rows = (
        db.query(LoginSession)
        .order_by(LoginSession.login_time.desc())
        .limit(20)
        .all()
    )
    return [
        {
            "id": r.id,
            "employee_id": r.employee_id,
            "login_time": str(r.login_time),
            "logout_time": str(r.logout_time) if r.logout_time else None,
            "status": r.status,
            "ip_address": r.ip_address,
        }
        for r in rows
    ]


@router.get("/recent-failures")
def recent_failures(
    admin=Depends(admin_required),
    db: Session = Depends(get_db),
):
    rows = (
        db.query(AuthLog)
        .filter(AuthLog.result == "FAILED")
        .order_by(AuthLog.time.desc())
        .limit(20)
        .all()
    )
    return [
        {
            "id": r.id,
            "user_id": r.user_id,
            "time": str(r.time),
            "result": r.result,
            "reason": r.reason,
        }
        for r in rows
    ]


@router.get("/security-audit")
def security_audit(
    admin=Depends(admin_required),
    db: Session = Depends(get_db),
):
    rows = (
        db.query(SecurityAudit)
        .order_by(SecurityAudit.timestamp.desc())
        .limit(100)
        .all()
    )
    return [
        {
            "id": r.id,
            "employee_id": r.employee_id,
            "action": r.action,
            "ip_address": r.ip_address,
            "timestamp": str(r.timestamp),
        }
        for r in rows
    ]


@router.get("/active-sessions")
def active_sessions(
    admin=Depends(admin_required),
    db: Session = Depends(get_db),
):
    rows = (
        db.query(LoginSession)
        .filter(LoginSession.status == "ACTIVE")
        .all()
    )
    return [
        {
            "id": r.id,
            "employee_id": r.employee_id,
            "login_time": str(r.login_time),
            "ip_address": r.ip_address,
        }
        for r in rows
    ]
