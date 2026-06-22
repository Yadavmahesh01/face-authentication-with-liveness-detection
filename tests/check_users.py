from app.core.database import SessionLocal
from app.models.user import User

db = SessionLocal()

users = db.query(User).all()

print("\nUSERS:\n")

for user in users:

    print(
        "ID =", user.id,
        "| EMPLOYEE =", user.employee_id,
        "| NAME =", user.full_name,
        "| EMAIL =", user.email,
        "| ROLE =", user.role,
        "| APPROVED =", user.approved,
        "| ACTIVE =", user.active
    )