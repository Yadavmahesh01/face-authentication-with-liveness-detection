from fastapi import (
    APIRouter,
    UploadFile,
    File,
    Depends
)

from app.services.recognition_service import (
    RecognitionService
)

from sqlalchemy.orm import Session

from app.core.database import (
    get_db
)

print("RECOGNITION ROUTE LOADED")

router = APIRouter()

# service = RecognitionService()
service = None




@router.post("/register")
async def register_face(
    user_id: str,
    image: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    print("REGISTER ENDPOINT HIT")

    global service

    if service is None:
        service = RecognitionService()

    image_bytes = await image.read()

    print("IMAGE SIZE =", len(image_bytes))

    return service.register_face(
        db,
        user_id,
        image_bytes
    )

@router.post("/verify")
async def verify_face(
    user_id: str,
    image: UploadFile = File(...),
    db: Session = Depends(get_db)
):

    global service

    if service is None:
        service = RecognitionService()

    image_bytes = await image.read()

    return service.verify_face(
        db,
        user_id,
        image_bytes
    )