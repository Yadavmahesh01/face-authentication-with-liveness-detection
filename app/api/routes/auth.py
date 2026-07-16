from fastapi import APIRouter, File, UploadFile, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.auth import get_current_user
from app.services.auth_service import AuthService
from app.cv.active.challenge_manager import (
    ChallengeManager
)

from app.cv.active.challenge_store import (
    challenge_manager
)

router = APIRouter()
service = None

@router.post("/login")
async def login(

    challenge: str,

    image: UploadFile = File(...),

    db: Session = Depends(get_db),

    current_user = Depends(get_current_user)

):
    global service
    if service is None:
        service = AuthService()

    image_bytes = await image.read()
    return service.authenticate(

    db,

    current_user.employee_id,

    image_bytes,

    challenge

)
@router.post(
    "/authenticate"
)
async def authenticate(

    challenge_id: str,

    challenge: str,

    image: UploadFile = File(...),

    db: Session = Depends(get_db),

    current_user = Depends(get_current_user)

):

    global service

    if service is None:

        service = AuthService()

    image_bytes = await image.read()

    if not challenge_manager.verify_challenge(challenge_id,challenge):

        return {
        "success": False,
        "message": "Invalid challenge"
    }

    challenge_manager.remove_challenge(challenge_id)

    return service.authenticate(

    db,

    current_user.employee_id,

    image_bytes,

    challenge

)