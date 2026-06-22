from fastapi import APIRouter
from fastapi import UploadFile
from fastapi import File
from fastapi import Form

from app.services.liveness_service import (
    LivenessService
)
from app.cv.active.challenge_manager import (
    ChallengeManager
)
from app.cv.active.challenge_store import (
    challenge_manager
)


router = APIRouter()

# service = LivenessService()

service = None



@router.post("/passive")
async def passive_liveness(
    image: UploadFile = File(...)
):
    global service

    if service is None:
        service = LivenessService()

    image_bytes = await image.read()

    return service.verify_passive(
        image_bytes
    )

@router.get(
    "/active/start"
)
def start_challenge():

    return (
    challenge_manager.create_challenge()
)

@router.post(
    "/active/verify"
)
async def verify_active(
    challenge: str = Form(...),
    image: UploadFile = File(...)
):

    global service

    if service is None:

        service = (
            LivenessService()
        )

    image_bytes = await image.read()

    return service.verify_active(
        challenge,
        image_bytes
    )
@router.get(
"/challenge"
)
def create_challenge():

    return (
    challenge_manager
    .create_challenge()
)

@router.get(
    "/three-challenges"
)
def three_challenges():

    return (
        challenge_manager
        .create_three_challenges()
    )