# from app.core.database import SessionLocal

# from app.models.user import User

# from passlib.context import CryptContext

# pwd_context = CryptContext(
#     schemes=["bcrypt"],
#     deprecated="auto"
# )

# db = SessionLocal()

# admin = User(

#     employee_id="admin",

#     full_name="System Admin",

#     email="admin@company.com",

#     password_hash=pwd_context.hash(
#         "admin123"
#     ),

#     role="admin",

#     approved=True,

#     active=True
# )

# db.add(admin)

# db.commit()

# print(
#     "ADMIN CREATED"
# )


from app.core.database import SessionLocal
from app.models.user import User
from app.core.security import hash_password

db = SessionLocal()

admin = User(

    employee_id="admin",

    full_name="System Admin",

    email="admin@company.com",

    password_hash=hash_password(
        "admin123"
    ),

    role="admin",

    approved=True,

    active=True,

    face_registered=True,

    failed_attempts=0,

    locked_until=None
)

db.add(admin)

db.commit()

print("ADMIN CREATED")