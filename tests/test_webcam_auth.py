# import cv2
# import requests

# from app.cv.camera.camera_manager import (
#     CameraManager
# )


# BASE_URL = (
#     "http://127.0.0.1:8000"
# )

# USER_ID = "mahesh"


# camera = CameraManager()

# print(
#     "Press SPACE to capture"
# )

# while True:

#     success, frame = (
#         camera.read()
#     )

#     if not success:

#         break

#     cv2.imshow(
#         "Authentication Camera",
#         frame
#     )

#     key = cv2.waitKey(1)

#     if key == 32:
#         break


# challenge_response = requests.get(
#     f"{BASE_URL}/api/liveness/active/start"
# )

# challenge_data = (
#     challenge_response.json()
# )

# challenge_id = (
#     challenge_data["challenge_id"]
# )

# challenge = (
#     challenge_data["challenge"]
# )

# print(
#     "\nCHALLENGE:",
#     challenge
# )

# print(
#     "\nPerform challenge then press SPACE"
# )

# while True:

#     success, frame = (
#         camera.read()
#     )

#     if not success:

#         break

#     display = frame.copy()

#     cv2.putText(
#         display,
#         f"Challenge: {challenge}",
#         (20, 50),
#         cv2.FONT_HERSHEY_SIMPLEX,
#         1,
#         (0, 255, 0),
#         2
#     )

#     cv2.imshow(
#         "Authentication Camera",
#         display
#     )

#     key = cv2.waitKey(1)

#     if key == 32:
#         break


# image_path = "temp_auth.jpg"

# cv2.imwrite(
#     image_path,
#     frame
# )

# with open(
#     image_path,
#     "rb"
# ) as image_file:

#     response = requests.post(
#         f"{BASE_URL}/api/auth/authenticate",
#         params={
#             "user_id": USER_ID,
#             "challenge_id": challenge_id,
#             "challenge": challenge
#         },
#         files={
#             "image": image_file
#         }
#     )

# print(
#     "\nRESULT:"
# )

# print(
#     response.json()
# )

# camera.release()


from app.cv.authentication.webcam_auth_controller import (
    WebcamAuthController
)

controller = (
    WebcamAuthController()
)

result = (
    controller.authenticate(
        "mahesh"
    )
)

print(
    "\nFINAL RESULT:",
    result
)