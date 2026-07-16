from typing import Dict, Any

from sqlalchemy.orm import Session

from app.services.auth_service import (
AuthService
)

class WebcamAuthService:


 def __init__(self) -> None:

    self.auth_service = (
        AuthService()
    )

 def authenticate(
    self,
    db: Session,
    employee_id: str,
    challenge: str,
    image_bytes: bytes
) -> Dict[str, Any]:

    return (

        self.auth_service.authenticate(

            db,

            employee_id,

            image_bytes,

            challenge
        )
    )

