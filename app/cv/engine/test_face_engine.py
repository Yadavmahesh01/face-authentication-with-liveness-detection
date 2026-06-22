import cv2

from app.cv.engine.face_analysis_engine import (
    FaceAnalysisEngine
)


engine = FaceAnalysisEngine()

cap = cv2.VideoCapture(0)

while True:

    success, frame = cap.read()

    if not success:
        break

    face_data = engine.analyze(
        frame
    )

    if face_data.face_detected:

        x1, y1, x2, y2 = (
            face_data.bbox
        )

        cv2.rectangle(
            frame,
            (x1, y1),
            (x2, y2),
            (0, 255, 0),
            2
        )

        cv2.circle(
            frame,
            face_data.nose_point,
            5,
            (0, 0, 255),
            -1
        )

        cv2.circle(
            frame,
            face_data.left_eye,
            5,
            (255, 0, 0),
            -1
        )

        cv2.circle(
            frame,
            face_data.right_eye,
            5,
            (255, 0, 0),
            -1
        )

        cv2.putText(
            frame,
            "FACE DETECTED",
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (0, 255, 0),
            2
        )

    cv2.imshow(
        "Face Analysis Engine",
        frame
    )

    key = cv2.waitKey(1)

    if key == 27:
        break

cap.release()

cv2.destroyAllWindows()