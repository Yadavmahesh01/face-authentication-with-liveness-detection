from fastapi import (
    Depends,
    HTTPException
)

from fastapi.security import (
    HTTPBearer,
    HTTPAuthorizationCredentials
)

from jose import (
    jwt,
    JWTError
)

from app.core.config import (
    settings
)

security = HTTPBearer()


def get_current_user(

    credentials:
    HTTPAuthorizationCredentials
    =
    Depends(security)

):

    token = credentials.credentials

    try:

        payload = jwt.decode(

            token,

            settings.SECRET_KEY,

            algorithms=[
                settings.ALGORITHM
            ]
        )

        return payload

    except JWTError:

        raise HTTPException(

            status_code=401,

            detail="Invalid Token"
        )
    
def admin_required(

    user=Depends(
        get_current_user
    )

):

    if user["role"] != "admin":

        raise HTTPException(

            status_code=403,

            detail="Admin Only"
        )

    return user    

def employee_required(

    user=Depends(
        get_current_user
    )

):

    if user["role"] not in [

        "admin",
        "employee"

    ]:

        raise HTTPException(

            status_code=403,

            detail="Employee Only"
        )

    return user