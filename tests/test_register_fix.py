from fastapi.testclient import TestClient
from app.main import app
from app.core.database import SessionLocal
from app.models.application import Application
from app.models.user import User

client = TestClient(app)

def test_duplicate_registration_check():
    db = SessionLocal()
    test_email = "test_duplicate_fix@email.com"

    try:
        # Clean up any leftover records first
        db.query(Application).filter_by(email=test_email).delete()
        db.query(User).filter_by(email=test_email).delete()
        db.commit()

        print("Testing duplicate check for PENDING application...")
        # 1. Insert application as pending
        app_pending = Application(
            employee_id="APP-TESTPENDING",
            full_name="Test Pending",
            email=test_email,
            password_hash="dummy_hash",
            status="pending"
        )
        db.add(app_pending)
        db.commit()

        # Send request with pending email
        # We don't need a real image since duplicate check happens first and should fail early
        response = client.post(
            f"/api/user/register?full_name=Test&email={test_email}&password=password123&date_of_birth=2000-01-01&phone_number=1234567890&address=test&government_id=123456789012&initial_deposit=0",
            files={"face_image": ("face.jpg", b"dummy_content", "image/jpeg")}
        )
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        data = response.json()
        print("Pending application response:", data)
        assert data["success"] is False
        assert data["message"] == "An application with this email is already pending review."

        print("Testing duplicate check for APPROVED application...")
        # 2. Update status of the application to approved
        app_pending.status = "approved"
        db.commit()

        # Send request with approved application email
        response = client.post(
            f"/api/user/register?full_name=Test&email={test_email}&password=password123&date_of_birth=2000-01-01&phone_number=1234567890&address=test&government_id=123456789012&initial_deposit=0",
            files={"face_image": ("face.jpg", b"dummy_content", "image/jpeg")}
        )
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        data = response.json()
        print("Approved application response:", data)
        assert data["success"] is False
        assert data["message"] == "Email already exists."

        print("All assertions passed successfully!")

    finally:
        # Clean up database records
        db.query(Application).filter_by(email=test_email).delete()
        db.query(User).filter_by(email=test_email).delete()
        db.commit()
        db.close()

if __name__ == "__main__":
    test_duplicate_registration_check()
