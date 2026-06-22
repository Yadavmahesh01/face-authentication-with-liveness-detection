from app.services.auth_service import (
AuthService
)

class WebcamAuthService:


 def __init__(self):

    self.auth_service = (
        AuthService()
    )

 def authenticate(

    self,

    db,

    employee_id,

    challenge,

    image_bytes
):

    return (

        self.auth_service.authenticate(

            db,

            employee_id,

            image_bytes,

            challenge
        )
    )

