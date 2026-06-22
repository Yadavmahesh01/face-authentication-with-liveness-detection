from app.core.database import (
    engine,
    Base
)
from app.models.security_audit import (
    SecurityAudit
)

# import models
from app.models.login_session import (
    LoginSession
)
from app.models.user import User
from app.models.auth_log import AuthLog
from app.models.face_profile import FaceProfile

Base.metadata.create_all(
    bind=engine
)

print(
    "DATABASE TABLES CREATED"
)