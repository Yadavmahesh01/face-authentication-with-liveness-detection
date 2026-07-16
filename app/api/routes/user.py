from typing import Optional
from fastapi import APIRouter, Depends, Request, UploadFile, File, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import hash_password
from app.core.auth import get_current_user

from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.repositories.login_session_repository import LoginSessionRepository
from app.repositories.security_audit_repository import SecurityAuditRepository

from app.services.user_service import UserService
from app.services.recognition_service import RecognitionService


router = APIRouter()


# --------------------------------------------------------
# Lazy Loaded Services
# --------------------------------------------------------

user_service = None

recognition_service = None


def get_user_service():

    global user_service

    if user_service is None:

        print("Loading UserService...")

        user_service = UserService()

    return user_service


def get_recognition_service():

    global recognition_service

    if recognition_service is None:

        print("Loading RecognitionService...")

        recognition_service = RecognitionService()

    return recognition_service


# --------------------------------------------------------
# Login
# --------------------------------------------------------

@router.post("/login")
def login(

    employee_id: str,

    password: str,

    request: Request,

    db: Session = Depends(get_db)

):

    repo = UserRepository(db)

    user = repo.authenticate_user(employee_id)

    ip_address = request.client.host

    service = get_user_service()

    return service.login(

        db,

        user,

        password,

        ip_address

    )


# --------------------------------------------------------
# Logout
# --------------------------------------------------------

@router.post("/logout")
def logout(

    session_id: int,

    db: Session = Depends(get_db)

):

    repo = LoginSessionRepository(db)

    session = repo.close_session(session_id)

    if session is None:

        return {

            "success": False

        }

    audit_repo = SecurityAuditRepository(db)

    audit_repo.create_log(

        employee_id=session.employee_id,

        action="LOGOUT",

        ip_address=session.ip_address

    )

    return {

        "success": True

    }


# --------------------------------------------------------
# Register
# --------------------------------------------------------

@router.post("/register")
async def register(
    full_name: str,
    email: str,
    password: str,
    date_of_birth: Optional[str] = None,
    phone_number: Optional[str] = None,
    address: Optional[str] = None,
    government_id: Optional[str] = None,
    initial_deposit: int = 0,
    face_image: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    print("REGISTER ENDPOINT HIT")
    from typing import Optional
    import random
    from pathlib import Path
    from app.core.config import settings
    
    repo = UserRepository(db)

    # --------------------------------------
    # Duplicate Email Check
    # --------------------------------------
    if db.query(User).filter_by(email=email).first():
        return {
            "success": False,
            "message": "Email already exists."
        }

    # Also check applications table to prevent multiple submissions and UNIQUE constraint failure
    from app.models.application import Application
    existing_app = db.query(Application).filter_by(email=email).first()
    if existing_app:
        if existing_app.status == "pending":
            return {
                "success": False,
                "message": "An application with this email is already pending review."
            }
        else:
            return {
                "success": False,
                "message": "Email already exists."
            }

    # --------------------------------------
    # Read and Verify Image
    # --------------------------------------
    image_bytes = await face_image.read()
    if not image_bytes:
        return {
            "success": False,
            "message": "No biometric image received."
        }

    # --------------------------------------
    # Extract Biometric Face Embedding
    # --------------------------------------
    recognition = get_recognition_service()
    face_embedding = recognition.compute_embedding(image_bytes)
    if face_embedding is None:
        return {
            "success": False,
            "message": "Biometric registration failed: No face detected. Please ensure your face is clearly visible and try again."
        }

    # Generate a unique application reference
    app_ref = f"APP-{random.randint(100000, 999999)}"
    while (
        repo.get_by_employee_id(app_ref) is not None 
        or db.query(Application).filter_by(employee_id=app_ref).first() is not None
    ):
        app_ref = f"APP-{random.randint(100000, 999999)}"

    # --------------------------------------
    # Create Application record
    # --------------------------------------
    from app.schemas.application import ApplicationCreate

    application_data = ApplicationCreate(
        employee_id=app_ref,
        full_name=full_name,
        email=email,
        password=password,
        initial_deposit=initial_deposit,
        date_of_birth=date_of_birth,
        phone_number=phone_number,
        address=address,
        government_id=government_id
    )

    app_record = repo.create_application(application_data, face_embedding=face_embedding)

    # Save raw photo temporarily
    pending_dir = Path(settings.FACES_DIR)
    pending_dir.mkdir(parents=True, exist_ok=True)
    try:
        with open(pending_dir / f"pending_{app_record.id}.jpg", "wb") as f:
            f.write(image_bytes)
    except Exception as e:
        print(f"Error saving pending biometric photo file: {e}")

    return {
        "success": True,
        "message": "Application submitted successfully. Await admin approval."
    }


# --------------------------------------------------------
# User Profile & Dashboard Access
# --------------------------------------------------------

@router.get("/profile")
def get_profile(
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Get authenticated user's profile information."""
    
    repo = UserRepository(db)
    user = repo.get_by_employee_id(current_user.employee_id)
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return {
        "success": True,
        "user_id": user.employee_id,
        "full_name": user.full_name,
        "email": user.email,
        "role": user.role,
        "approved": user.approved,
        "active": user.active,
        "face_registered": user.face_registered,
        "created_at": str(user.created_at),
    }


@router.get("/dashboard-access")
def check_dashboard_access(
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    Check if user can access the dashboard.
    
    Returns access status after verification steps:
    1. User must be approved
    2. User must be active
    3. User's face must be verified/registered
    """
    
    repo = UserRepository(db)
    user = repo.get_by_employee_id(current_user.employee_id)
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    can_access = user.approved and user.active and user.face_registered
    
    return {
        "success": can_access,
        "user_id": user.employee_id,
        "full_name": user.full_name,
        "role": user.role,
        "approved": user.approved,
        "active": user.active,
        "face_registered": user.face_registered,
        "can_access_dashboard": can_access,
        "message": "Dashboard access granted" if can_access else "Complete all verification steps"
    }


@router.post("/verify-recognition")
async def verify_recognition(
    image: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    Final identity verification before dashboard access.
    
    This endpoint performs the final recognition check after
    liveness verification to ensure the authenticated user is
    the actual account holder.
    """
    
    repo = UserRepository(db)
    user = repo.get_by_employee_id(current_user.employee_id)
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    if not user.face_registered:
        return {
            "success": False,
            "message": "Face not registered for this account",
            "can_access_dashboard": False
        }
    
    image_bytes = await image.read()
    recognition = get_recognition_service()
    result = recognition.verify_face(db, current_user.employee_id, image_bytes)
    
    can_access = result.get("success", False) and result.get("matched", False)
    
    return {
        **result,
        "user_id": current_user.employee_id,
        "can_access_dashboard": can_access
    }