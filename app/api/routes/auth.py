from fastapi import APIRouter, File, UploadFile, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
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
    user_id: str,
    challenge: str,
    image: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    global service
    if service is None:
        service = AuthService()

    image_bytes = await image.read()
    return service.authenticate(
        db,
        user_id,
        image_bytes,
        challenge
    )

@router.post(
    "/authenticate"
)
async def authenticate(
    user_id: str,
    challenge_id: str,
    challenge: str,
    image: UploadFile = File(...),
    db: Session = Depends(get_db)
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
    user_id,
    image_bytes,
    challenge
)