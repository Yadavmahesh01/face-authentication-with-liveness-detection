from sqlalchemy.orm import Session

from app.models.user import User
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
            User.employee_id
            ==
            employee_id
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

        active=False,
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

     self.db.commit()

     self.db.refresh(user)

     return user 