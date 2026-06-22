import cv2
import requests
import time

def main():
    user_id = input("Enter user ID to authenticate: ").strip()
    if not user_id:
        user_id = "mahesh"
        
    print(f"Authenticating user: {user_id}")

    # Step 1: Start Active Liveness challenge
    try:
        res = requests.get("http://127.0.0.1:8000/api/liveness/active/start")
        challenge = res.json().get("challenge", "BLINK")
    except Exception as e:
        print("Failed to get challenge from backend. Defaulting to BLINK.", e)
        challenge = "BLINK"

    print("\n" + "="*40)
    print(f"ACTIVE LIVENESS CHALLENGE: {challenge}")
    print("="*40)
    print("Webcam will open in 3 seconds. Prepare to perform the challenge!")
    for i in range(3, 0, -1):
        print(f"{i}...")
        time.sleep(1)

    # Open webcam
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Error: Could not open webcam.")
        return

    print("Webcam open! Press 'SPACE' to capture photo and authenticate, or 'q' to quit.")

    while True:
        ret, frame = cap.read()
        if not ret:
            print("Error: Could not read frame.")
            break

        # Display frame
        cv2.putText(frame, f"Challenge: {challenge}", (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        cv2.putText(frame, "Press SPACE to Capture", (10, frame.shape[0] - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        cv2.imshow("Face Auth - Capture", frame)

        key = cv2.waitKey(1) & 0xFF
        if key == ord(' '):
            # Capture frame
            captured_frame = frame.copy()
            break
        elif key == ord('q'):
            captured_frame = None
            break

    cap.release()
    cv2.destroyAllWindows()

    if captured_frame is None:
        print("Authentication cancelled.")
        return

    # Convert captured frame to jpg bytes
    success, buffer = cv2.imencode('.jpg', captured_frame)
    if not success:
        print("Error: Could not encode image.")
        return
    image_bytes = buffer.tobytes()

    # Step 2: Send authentication request to backend
    url = f"http://127.0.0.1:8000/api/auth/login?user_id={user_id}&challenge={challenge}"
    files = {"image": ("image.jpg", image_bytes, "image/jpeg")}

    print("Sending authentication request...")
    start_time = time.time()
    try:
        response = requests.post(url, files=files)
        elapsed = time.time() - start_time
        print(f"Response received in {elapsed:.2f}s:")
        print(response.status_code, response.json())
    except Exception as e:
        print("Request failed:", e)

if __name__ == "__main__":
    main()
