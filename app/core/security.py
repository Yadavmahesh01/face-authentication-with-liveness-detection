from datetime import datetime
from datetime import timedelta

from jose import jwt
from jose import JWTError

from passlib.context import CryptContext

from fastapi import Depends
from fastapi import HTTPException

from fastapi.security import OAuth2PasswordBearer

from app.core.config import settings

pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto"
)

SECRET_KEY = settings.SECRET_KEY

ALGORITHM = settings.ALGORITHM
oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/api/user/login"
)

def hash_password(
    password: str
):

    return pwd_context.hash(
        password
    )


def verify_password(
    plain_password,
    hashed_password
):

    return pwd_context.verify(
        plain_password,
        hashed_password
    )


def create_access_token(
    data: dict
):

    payload = data.copy()

    expire = (
        datetime.utcnow()
        +
        timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    )

    if "employee_id" not in payload and payload.get("sub"):
        payload["employee_id"] = payload["sub"]

    payload.update(
        {
            "exp": expire
        }
    )

    return jwt.encode(
        payload,
        SECRET_KEY,
        algorithm=ALGORITHM
    )

def create_refresh_token(
    data: dict
):

    payload = data.copy()

    expire = (
        datetime.utcnow()
        +
        timedelta(days=7)
    )

    payload.update(
        {
            "exp": expire
        }
    )

    return jwt.encode(
        payload,
        SECRET_KEY,
        algorithm=ALGORITHM
    )

def decode_access_token(
    token: str
):

    try:

        payload = jwt.decode(

            token,

            SECRET_KEY,

            algorithms=[ALGORITHM]

        )

        return payload

    except JWTError:

        return None
    
def get_current_user(

    token: str = Depends(oauth2_scheme)

):

    payload = decode_access_token(token)

    if payload is None:

        raise HTTPException(

            status_code=401,

            detail="Invalid Token"

        )

    return payload    
