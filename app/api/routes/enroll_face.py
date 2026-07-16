"""
enroll_face.py

Final recognition endpoint after liveness checks.

This endpoint:
1. Runs after passive liveness → active liveness checks
2. Verifies that the user is the account holder (identity verification)
3. Compares current face against enrolled face embedding
4. Grants dashboard access only if identity is confirmed

Flow:
  WebSocket (PASSIVE + ACTIVE) → enroll_face (RECOGNITION) → Dashboard
"""

from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Dict, Any

from app.core.database import get_db
from app.core.auth import get_current_user
from app.services.recognition_service import RecognitionService
from app.repositories.user_repository import UserRepository

router = APIRouter()

# Service singleton
_service = None


def _get_service():
    global _service
    if _service is None:
        _service = RecognitionService()
    return _service


@router.post("/recognize")
async def recognize_face(
    image: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
) -> Dict[str, Any]:
    """
    Final identity verification after liveness checks.
    
    Verifies that the person in the image matches the registered face
    for the authenticated user. If verification fails, access is denied.
    
    Returns:
        {
            "success": True/False,
            "matched": True/False,
            "message": "...",
            "user_id": "...",
            "can_access_dashboard": True/False
        }
    """
    
    user_repo = UserRepository(db)
    user = user_repo.get_by_employee_id(current_user.employee_id)
    
    # Verify user exists and has completed profile
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    if not user.approved:
        return {
            "success": False,
            "matched": False,
            "message": "User account is not approved yet",
            "user_id": current_user.employee_id,
            "can_access_dashboard": False
        }
    
    if not user.active:
        return {
            "success": False,
            "matched": False,
            "message": "User account is inactive",
            "user_id": current_user.employee_id,
            "can_access_dashboard": False
        }
    
    if not user.face_registered:
        return {
            "success": False,
            "matched": False,
            "message": "Face not registered for this account",
            "user_id": current_user.employee_id,
            "can_access_dashboard": False
        }
    
    # Read and verify the face
    image_bytes = await image.read()
    
    service = _get_service()
    result = service.verify_face(db, current_user.employee_id, image_bytes)
    
    # Add dashboard access flag
    can_access = result.get("success", False) and result.get("matched", False)
    
    return {
        **result,
        "user_id": current_user.employee_id,
        "can_access_dashboard": can_access
    }


@router.post("/verify-identity")
async def verify_identity(
    image: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
) -> Dict[str, Any]:
    """
    Identity verification endpoint for dashboard access.
    
    Alternative endpoint name for clarity - same as /recognize.
    Used to explicitly verify that the authenticated user is who they claim.
    """
    
    return await recognize_face(image, db, current_user)


@router.post("/enroll")
async def enroll_face(
    image: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
) -> Dict[str, Any]:
    """
    Enroll/register face for the authenticated user.
    
    After admin approval, users can register their face via this endpoint.
    Only approved users can enroll.
    """
    
    user_repo = UserRepository(db)
    user = user_repo.get_by_employee_id(current_user.employee_id)

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    if not user.approved:
        return {
            "success": False,
            "message": "User account is not approved yet",
            "user_id": current_user.employee_id,
            "redirect": "/login"
        }

    if not user.active:
        return {
            "success": False,
            "message": "User account is inactive",
            "user_id": current_user.employee_id,
            "redirect": "/login"
        }

    if user.face_registered:
        return {
            "success": True,
            "already_registered": True,
            "message": "Face is already registered for this employee.",
            "user_id": current_user.employee_id,
            "redirect": "/webcam-auth"
        }

    image_bytes = await image.read()
    service = _get_service()

    # Register face only. Matching is performed later in /webcam-auth.
    result = service.register_face(
        db,
        current_user.employee_id,
        image_bytes
    )

    return {
        **result,
        "already_registered": False,
        "user_id": current_user.employee_id,
        "redirect": "/webcam-auth" if result.get("success") else None
    }
