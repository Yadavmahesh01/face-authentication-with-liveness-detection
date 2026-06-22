from app.models.security_audit import (
    SecurityAudit
)


class SecurityAuditRepository:

    def __init__(
        self,
        db
    ):
        self.db = db

    def create_log(
        self,
        employee_id,
        action,
        ip_address
    ):

        log = SecurityAudit(

            employee_id=employee_id,

            action=action,

            ip_address=ip_address
        )

        self.db.add(log)

        self.db.commit()

        self.db.refresh(log)

        return log