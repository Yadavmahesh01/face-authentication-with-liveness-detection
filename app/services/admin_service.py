from app.repositories.user_repository import UserRepository
from app.core.security import hash_password


class AdminService:

    def create_employee(
        self,
        db,
        employee_id,
        full_name,
        email,
        password
    ):

        repo = UserRepository(db)

        existing = repo.get_by_employee_id(
            employee_id
        )

        if existing:

            return {
                "success": False,
                "message": "Employee Already Exists"
            }

        user = repo.create_user(
            employee_id=employee_id,
            full_name=full_name,
            email=email,
            password_hash=hash_password(
                password
            )
        )

        return {
            "success": True,
            "employee_id": user.employee_id
        }