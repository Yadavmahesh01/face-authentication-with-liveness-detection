from mediapipe.tasks import python
from mediapipe.tasks.python import vision


model_path = "storage/models/mediapipe/face_landmarker.task"

base_options = python.BaseOptions(
    model_asset_path=model_path
)

options = vision.FaceLandmarkerOptions(
    base_options=base_options,
    num_faces=1
)

landmarker = vision.FaceLandmarker.create_from_options(
    options
)

print("LANDMARKER LOADED SUCCESSFULLY")