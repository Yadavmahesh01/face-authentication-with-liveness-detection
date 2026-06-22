# import cv2


# class CameraManager:

#     def __init__(
#         self,
#         camera_id=0
#     ):

#         self.cap = cv2.VideoCapture(
#             camera_id
#         )

#     def read(self):

#         success, frame = (
#             self.cap.read()
#         )

#         if not success:

#             return None

#         return frame

#     def release(self):

#         self.cap.release()

#         cv2.destroyAllWindows()


import cv2


class CameraManager:

    def __init__(
        self,
        camera_id=0
    ):

        self.cap = cv2.VideoCapture(
            camera_id
        )

    def read(self):

       success, frame = self.cap.read()

       print("CAMERA READ CALLED")
       print(type(frame))

       if not success:
          return None

       return frame

    def release(self):

        self.cap.release()

        cv2.destroyAllWindows()