from app.models.face_profile import (
    FaceProfile
)


class FaceProfileRepository:

    def __init__(
        self,
        db
    ):
        self.db = db

    def get_by_employee_id(
        self,
        employee_id
    ):

        return (
            self.db.query(
                FaceProfile
            )
            .filter(
                FaceProfile.employee_id
                ==
                employee_id
            )
            .first()
        )

    def create(
        self,
        employee_id,
        embedding_path
    ):

        profile = FaceProfile(

            employee_id=employee_id,

            embedding_path=embedding_path
        )

        self.db.add(profile)

        self.db.commit()

        self.db.refresh(profile)

        return profile

    def update_path(
        self,
        employee_id,
        embedding_path
    ):

        profile = (
            self.get_by_employee_id(
                employee_id
            )
        )

        if profile:

            profile.embedding_path = (
                embedding_path
            )

            self.db.commit()

            self.db.refresh(profile)

        return profile