from pathlib import Path

model_path = Path(
    "storage/models/mediapipe/blaze_face_short_range.tflite"
)

print(model_path.exists())
print(model_path.stat().st_size)