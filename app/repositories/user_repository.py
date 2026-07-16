from typing import Optional
from sqlalchemy.orm import Session

from app.models.user import User
from app.models.application import Application
from app.schemas.application import ApplicationCreate
from datetime import datetime
from datetime import timedelta

class UserRepository:

    def __init__(
        self,
        db: Session
    ):
        self.db = db

    def create(
        self,
        user
    ):

        self.db.add(user)

        self.db.commit()

        self.db.refresh(user)

        return user

    def get_by_employee_id(
        self,
        employee_id
    ):

        return (
            self.db.query(User)
            .filter(
                User.employee_id
                ==
                employee_id
            )
            .first()
        )

    def get_all(self):

        return (
            self.db.query(User)
            .all()
        )
    
    def get_pending_users(
    self
):

        return (

        self.db.query(User)

        .filter(
            User.approved == False
        )

        .all()
    )
    def authenticate_user(
        self,
        employee_id
    ):
        return (
            self.db.query(User)
            .filter(
                (User.employee_id == employee_id) |
                (User.email == employee_id)
            )
            .first()
        )

    def approve_user(
    self,
    employee_id
):

     user = self.get_by_employee_id(
        employee_id
    )

     if not user:
        return None

     user.approved = True
     user.active = True

     self.db.commit()

     self.db.refresh(user)

     return user
    


    def create_user(
    self,
    employee_id,
    full_name,
    email,
    password_hash
):

     user = User(

        employee_id=employee_id,

        full_name=full_name,

        email=email,

        password_hash=password_hash,

        role="employee",

        approved=False,

        active=True,
        face_registered=False,
        failed_attempts=0,
        locked_until=None
    )

     self.db.add(user)

     self.db.commit()

     self.db.refresh(user)

     return user
    

    def record_failed_login(
    self,
    employee_id
):

     user = self.get_by_employee_id(
        employee_id
    )

     if not user:
        return

     user.failed_attempts += 1

     if user.failed_attempts >= 5:

        user.locked_until = (
            datetime.utcnow()
            +
            timedelta(
                minutes=15
            )
        )

     self.db.commit()

    def reset_failed_login(
    self,
    employee_id
):

     user = self.get_by_employee_id(
        employee_id
    )

     if not user:
        return

     user.failed_attempts = 0

     user.locked_until = None

     self.db.commit() 

    def mark_face_registered(
    self,
    employee_id
):

     user = self.get_by_employee_id(
        employee_id
    )

     if not user:
        return None

     user.face_registered = True

     user.active = True
    def create_application(self, application_data: ApplicationCreate, face_embedding: Optional[bytes] = None):
        from app.core.security import hash_password
        dob = None
        if application_data.date_of_birth:
            try:
                dob = datetime.strptime(application_data.date_of_birth, "%Y-%m-%d")
            except ValueError:
                pass

        app = Application(
            employee_id=application_data.employee_id,
            full_name=application_data.full_name,
            email=application_data.email,
            initial_deposit=application_data.initial_deposit,
            password_hash=hash_password(application_data.password),
            date_of_birth=dob,
            phone_number=application_data.phone_number,
            address=application_data.address,
            government_id=application_data.government_id,
            face_embedding=face_embedding,
            status="pending",
        )
        self.db.add(app)
        self.db.commit()
        self.db.refresh(app)
        return app

    def get_pending_applications(self):
        """Return all applications with status pending."""
        return self.db.query(Application).filter(Application.status == "pending").all()

    def approve_application(self, application_id: int, customer_id: str, account_number: str):
        """Approve an application: create a User with the provided Customer ID & Account Number,
        copy KYC details and face embedding, and update Application status.
        Returns the created User instance.
        """
        # Load application
        app = self.db.query(Application).filter(Application.id == application_id, Application.status == "pending").first()
        if not app:
            return None

        # Create User record
        user = User(
            employee_id=customer_id,
            customer_id=customer_id,
            full_name=app.full_name,
            email=app.email,
            password_hash=app.password_hash,
            role="customer",
            approved=True,
            active=True,
            face_registered=(app.face_embedding is not None),
            face_embedding=app.face_embedding,
            account_number=account_number,
            initial_deposit=app.initial_deposit,
            date_of_birth=app.date_of_birth,
            phone_number=app.phone_number,
            address=app.address,
            government_id=app.government_id,
        )

        # Rename face image if exists
        import os
        from pathlib import Path
        from app.core.config import settings
        faces_dir = Path(settings.FACES_DIR)
        pending_path = faces_dir / f"pending_{app.id}.jpg"
        if pending_path.exists():
            dest_path = faces_dir / f"{customer_id}.jpg"
            dest_path.parent.mkdir(parents=True, exist_ok=True)
            try:
                if dest_path.exists():
                    os.remove(dest_path)
                os.rename(pending_path, dest_path)
                user.image_path = str(dest_path)
            except Exception as e:
                print(f"Error renaming biometric photo: {e}")

        self.db.add(user)
        # Update application status
        app.status = "approved"
        app.approved_at = datetime.utcnow()
        self.db.commit()
        self.db.refresh(user)
        self.db.refresh(app)
        return user
