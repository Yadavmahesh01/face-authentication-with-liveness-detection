import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import cv2
from app.services.auth_service import AuthService
from app.core.database import SessionLocal, Base, engine
from app.models.auth_log import AuthLog

def test_pipeline():
    print("Initializing AuthService...")
    auth_service = AuthService()
    print("AuthService initialized successfully!")

    print("Reading image...")
    img_path = r"C:\Users\mahesh yadav\.gemini\antigravity-ide\brain\ba5a421d-e886-40f0-9ef1-d771d1b1283a\test_face_1781159417259.png"
    frame = cv2.imread(img_path)
    if frame is None:
        print("Error: Could not read test image.")
        return
    
    print("Image shape:", frame.shape)

    # Convert to bytes
    _, buffer = cv2.imencode('.jpg', frame)
    image_bytes = buffer.tobytes()

    # Create DB Session
    db = SessionLocal()
    try:
        # Step 1: Run authentication pipeline with an unregistered user
        print("\n--- Running auth pipeline for unregistered user 'stranger' ---")
        res1 = auth_service.authenticate(db, "stranger", image_bytes, "BLINK")
        print("Result:", res1)

        # Step 2: Run authentication pipeline with registered user 'test_user'
        print("\n--- Running auth pipeline for registered user 'test_user' ---")
        res2 = auth_service.authenticate(db, "test_user", image_bytes, "BLINK")
        print("Result:", res2)

        # Step 3: Check database logs
        print("\n--- Querying AuthLogs from Database ---")
        logs = db.query(AuthLog).all()
        print(f"Total log entries: {len(logs)}")
        for log in logs[-5:]:  # Print last 5 logs
            print(f"ID: {log.id} | User: {log.user_id} | Time: {log.time} | Result: {log.result} | Reason: {log.reason}")

    finally:
        db.close()

if __name__ == "__main__":
    test_pipeline()
