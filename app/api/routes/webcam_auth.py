from fastapi import APIRouter
from fastapi import UploadFile
from fastapi import File
from fastapi import Depends
from fastapi import Form

from sqlalchemy.orm import Session

from app.core.database import get_db
from app.cv.active.challenge_store import (
    challenge_manager
)

from app.services.webcam_auth_service import (
WebcamAuthService
)

router = APIRouter()

service = WebcamAuthService()

@router.post(
"/authenticate"
)

async def authenticate(

employee_id: str = Form(...),

challenge_id: str = Form(...),

challenge: str = Form(...),

image: UploadFile = File(...),

db: Session = Depends(get_db)

):

   image_bytes = await image.read()

   if not challenge_manager.verify_challenge(

    challenge_id,

    challenge

):

        return {

        "success": False,

        "message":
        "Invalid Challenge"
    }

   challenge_manager.remove_challenge(
    challenge_id
)
   return service.authenticate(

    db,

    employee_id,

    challenge,

    image_bytes
)
