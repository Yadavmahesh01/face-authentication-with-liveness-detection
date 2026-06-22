import cv2

from app.cv.engine.face_analysis_engine import (
    FaceAnalysisEngine
)

from app.cv.passive.passive_pipeline import (
    PassivePipeline
)

engine = FaceAnalysisEngine()

pipeline = PassivePipeline()

cap = cv2.VideoCapture(0)

real_frames = 0
total_frames = 0

while True:

    success, frame = cap.read()

    if not success:
        break

    face_data = engine.analyze(
        frame
    )

    if face_data.face_detected:

        result = pipeline.verify(
            face_data.face_crop
        )

        total_frames += 1

        if result["is_real"]:
            real_frames += 1

        ratio = (
            real_frames /
            max(total_frames, 1)
        )

        color = (
            (0, 255, 0)
            if result["is_real"]
            else (0, 0, 255)
        )

        x1, y1, x2, y2 = (
            face_data.bbox
        )

        cv2.rectangle(
            frame,
            (x1, y1),
            (x2, y2),
            color,
            2
        )

        cv2.putText(
            frame,
            f"{result['label']} "
            f"{result['confidence']:.2f}",
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            color,
            2
        )

        cv2.putText(
            frame,
            f"Ratio: {ratio:.2f}",
            (20, 80),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (255, 255, 0),
            2
        )

    cv2.imshow(
        "Passive Liveness",
        frame
    )

    if cv2.waitKey(1) == 27:
        break

cap.release()

cv2.destroyAllWindows()