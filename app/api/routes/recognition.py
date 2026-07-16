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
from app.core.auth import get_current_user
print("RECOGNITION ROUTE LOADED")

router = APIRouter()


service = None




@router.post("/register")
async def register_face(

    image: UploadFile = File(...),

    db: Session = Depends(get_db),

    current_user = Depends(get_current_user)

):
    print("REGISTER ENDPOINT HIT")

    global service

    if service is None:

       print("Loading RecognitionService...")

       service = RecognitionService()

    image_bytes = await image.read()

    print("IMAGE SIZE =", len(image_bytes))

    return service.register_face(

    db,

    current_user.employee_id,

    image_bytes

)

@router.post("/verify")
async def verify_face(

    image: UploadFile = File(...),

    db: Session = Depends(get_db),

    current_user = Depends(get_current_user)

):
    global service

    if service is None:

       print("Loading RecognitionService...")

       service = RecognitionService()
    
    image_bytes = await image.read()

    return service.verify_face(

    db,

    current_user.employee_id,

    image_bytes

)