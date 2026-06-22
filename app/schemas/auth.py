from pydantic import BaseModel


class AuthenticationRequest(
    BaseModel
):

    challenge_id: str
    challenge: str