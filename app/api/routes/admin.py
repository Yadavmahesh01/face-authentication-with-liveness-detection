from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import admin_required
from app.core.security import hash_password
from app.models.user import User
from app.repositories.user_repository import UserRepository

router = APIRouter()


@router.post("/create-employee")
def create_employee(
    employee_id: str,
    full_name: str,
    email: str,
    password: str,
    admin=Depends(admin_required),
    db: Session = Depends(get_db),
):
    repo = UserRepository(db)
    if repo.get_by_employee_id(employee_id):
        return {"success": False, "message": "Employee ID already exists"}

    user = User(
        employee_id=employee_id,
        full_name=full_name,
        email=email,
        password_hash=hash_password(password),
        role="employee",
        approved=False,
        active=False,
        face_registered=False,
    )
    repo.create(user)
    return {"success": True, "employee_id": employee_id}


@router.post("/approve-employee")
def approve_employee(
    employee_id: str,
    admin=Depends(admin_required),
    db: Session = Depends(get_db),
):
    repo = UserRepository(db)
    user = repo.approve_user(employee_id)
    if not user:
        return {"success": False, "message": "Employee not found"}
    return {"success": True, "employee_id": employee_id}


@router.post("/disable-employee")
def disable_employee(
    employee_id: str,
    admin=Depends(admin_required),
    db: Session = Depends(get_db),
):
    repo = UserRepository(db)
    user = repo.get_by_employee_id(employee_id)
    if not user:
        return {"success": False, "message": "Employee not found"}
    user.active = False
    db.commit()
    return {"success": True, "employee_id": employee_id}


@router.post("/remove-employee")
def remove_employee(
    employee_id: str,
    admin=Depends(admin_required),
    db: Session = Depends(get_db),
):
    repo = UserRepository(db)
    user = repo.get_by_employee_id(employee_id)
    if not user:
        return {"success": False, "message": "Employee not found"}
    db.delete(user)
    db.commit()
    return {"success": True, "employee_id": employee_id}


@router.post("/reset-access")
def reset_access(
    employee_id: str,
    admin=Depends(admin_required),
    db: Session = Depends(get_db),
):
    """Reset failed login attempts and unlock account."""
    repo = UserRepository(db)
    user = repo.get_by_employee_id(employee_id)
    if not user:
        return {"success": False, "message": "Employee not found"}
    repo.reset_failed_login(employee_id)
    return {"success": True, "employee_id": employee_id}


@router.get("/pending-users")
def pending_users(
    admin=Depends(admin_required),
    db: Session = Depends(get_db),
):
    repo = UserRepository(db)
    users = repo.get_pending_users()
    return [
        {
            "employee_id": u.employee_id,
            "full_name": u.full_name,
            "email": u.email,
            "approved": u.approved,
            "active": u.active,
            "face_registered": u.face_registered,
            "role": u.role,
            "created_at": str(u.created_at) if u.created_at else None,
        }
        for u in users
    ]


@router.get("/all-users")
def all_users(
    admin=Depends(admin_required),
    db: Session = Depends(get_db),
):
    repo = UserRepository(db)
    users = repo.get_all()
    return [
        {
            "employee_id": u.employee_id,
            "full_name": u.full_name,
            "email": u.email,
            "approved": u.approved,
            "active": u.active,
            "face_registered": u.face_registered,
            "role": u.role,
            "created_at": str(u.created_at) if u.created_at else None,
        }
        for u in users
        if u.role != "admin"
    ]
