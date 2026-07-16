import time
import cv2
import numpy as np

from pathlib import Path
from app.core.config import settings

from app.cv.camera.camera_manager import CameraManager

from app.cv.engine.face_analysis_engine import (
    FaceAnalysisEngine
)
from app.cv.passive.motion_analyzer import (
    MotionAnalyzer
)

from app.cv.passive.texture_analyzer import (
    TextureAnalyzer
)
from app.cv.passive.silent_face_detector import (
    SilentFaceDetector
)

from app.cv.active.active_pipeline import (
    ActivePipeline
)

from app.cv.active.challenge_manager import (
    ChallengeManager
)

from app.cv.recognition.recognition_pipeline import (
    RecognitionPipeline
)





class WebcamAuthController:

    def __init__(self):
        self.motion_analyzer = (
            MotionAnalyzer()
)

        self.texture_analyzer = (
            TextureAnalyzer()
)
        self.camera = (
            CameraManager()
        )
        print(
    CameraManager.__module__
)
        self.face_engine = (
            FaceAnalysisEngine()
        )

        self.passive_detector = (
    SilentFaceDetector()
)

        self.active_pipeline = (
            ActivePipeline()
        )

        self.recognition_pipeline = (
            RecognitionPipeline()
        )

        self.challenge_manager = (
            ChallengeManager()
        )

    def run_passive(self):

      print(
        "\nPASSIVE STARTED"
    )

      REQUIRED_FRAMES = 10

      REQUIRED_RATIO = 0.70

      total_frames = 0

      real_frames = 0

      while total_frames < REQUIRED_FRAMES:

        frame = self.camera.read()

        if frame is None:

            continue

        face_data = (
            self.face_engine.analyze(
                frame
            )
        )

        if not face_data.face_detected:

            cv2.putText(
                frame,
                "NO FACE",
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0, 0, 255),
                2
            )

            cv2.imshow(
                "Authentication",
                frame
            )

            cv2.waitKey(1)

            continue

        result = (
            self.passive_detector.predict(
                face_data.face_crop
            )
        )

        motion_score = (
            self.motion_analyzer.calculate(
                frame
            )
        )

        texture_score = (
            self.texture_analyzer.calculate(
                face_data.face_crop
            )
        )

        total_frames += 1

        if result["is_real"]:

            real_frames += 1

        ratio = (
            real_frames /
            total_frames
        )

        x1, y1, x2, y2 = (
            face_data.bbox
        )

        color = (
            (0, 255, 0)
            if result["is_real"]
            else (0, 0, 255)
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
            f"SilentFace : {result['label']}",
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            color,
            2
        )

        cv2.putText(
            frame,
            f"Confidence : {result['confidence']:.2f}",
            (20, 80),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (255,255,255),
            2
        )

        cv2.putText(
            frame,
            f"Motion : {motion_score:.2f}",
            (20,120),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (255,255,0),
            2
        )

        cv2.putText(
            frame,
            f"Texture : {texture_score:.2f}",
            (20,160),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (255,255,0),
            2
        )

        cv2.putText(
            frame,
            f"Real Frames : {real_frames}/{total_frames}",
            (20,200),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0,255,255),
            2
        )

        cv2.imshow(
            "Authentication",
            frame
        )

        cv2.waitKey(1)

        #
        # VERY IMPORTANT
        #
        # Sample every 300ms
        #

        time.sleep(0.3)

      final_ratio = (
        real_frames /
        total_frames
    )

      if final_ratio >= REQUIRED_RATIO:

        passed_frame = frame.copy()

        cv2.putText(
            passed_frame,
            "PASSIVE PASSED",
            (20, 260),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (0,255,0),
            3
        )

        cv2.putText(
            passed_frame,
            "REAL FACE VERIFIED",
            (20, 310),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (0,255,0),
            3
        )

        cv2.imshow(
            "Authentication",
            passed_frame
        )

        cv2.waitKey(1500)

        return True

      failed_frame = frame.copy()

      cv2.putText(
        failed_frame,
        "PASSIVE FAILED",
        (20,260),
        cv2.FONT_HERSHEY_SIMPLEX,
        1,
        (0,0,255),
        3
    )

      cv2.imshow(
        "Authentication",
        failed_frame
    )

      cv2.waitKey(1500)

      return False
    
    def run_active(
    self,
    challenge
):

     print(
        f"\nACTIVE STARTED: {challenge}"
    )

     start_time = time.time()

     initial_nose = None

     blink_count = 0

     smile_count = 0

     while True:

        frame = self.camera.read()

        if frame is None:

            continue

        face_data = (
            self.face_engine.analyze(
                frame
            )
        )

        if not face_data.face_detected:

            cv2.putText(
                frame,
                "NO FACE DETECTED",
                (20,40),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0,0,255),
                2
            )

            cv2.imshow(
                "Authentication",
                frame
            )

            cv2.waitKey(1)

            continue

        #
        # STORE INITIAL NOSE
        #

        if initial_nose is None:

            initial_nose = (
                face_data.nose_point
            )

        #
        # TIMER
        #

        remaining = max(
            0,
            15 - int(
                time.time()
                - start_time
            )
        )

        #
        # UI
        #

        cv2.putText(
            frame,
            "ACTIVE LIVENESS",
            (20,40),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (0,255,0),
            2
        )

        cv2.putText(
            frame,
            f"CHALLENGE: {challenge}",
            (20,90),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (255,255,0),
            2
        )

        cv2.putText(
            frame,
            f"TIME LEFT: {remaining}",
            (20,140),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0,255,255),
            2
        )

        #
        # BLINK
        #

        if challenge == "BLINK":

            if self.active_pipeline.verify(
                challenge,
                face_data
            ):

                blink_count += 1

            cv2.putText(
                frame,
                f"BLINK COUNT: {blink_count}/3",
                (20,190),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (255,255,255),
                2
            )

            if blink_count >= 3:

                cv2.putText(
                    frame,
                    "BLINK PASSED",
                    (20,240),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1,
                    (0,255,0),
                    3
                )

                cv2.imshow(
                    "Authentication",
                    frame
                )

                cv2.waitKey(1000)

                return True

        #
        # SMILE
        #

        elif challenge == "SMILE":

            if self.active_pipeline.verify(
                challenge,
                face_data
            ):

                smile_count += 1

            cv2.putText(
                frame,
                f"SMILE COUNT: {smile_count}/10",
                (20,190),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (255,255,255),
                2
            )

            if smile_count >= 10:

                cv2.putText(
                    frame,
                    "SMILE PASSED",
                    (20,240),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1,
                    (0,255,0),
                    3
                )

                cv2.imshow(
                    "Authentication",
                    frame
                )

                cv2.waitKey(1000)

                return True

        #
        # TURN LEFT
        #

        elif challenge == "TURN_LEFT":

            if self.active_pipeline.verify(
                challenge,
                face_data,
                initial_nose
            ):

                return True

        #
        # TURN RIGHT
        #

        elif challenge == "TURN_RIGHT":

            if self.active_pipeline.verify(
                challenge,
                face_data,
                initial_nose
            ):

                return True

        #
        # NOD
        #

        elif challenge == "NOD":

            if self.active_pipeline.verify(
                challenge,
                face_data,
                initial_nose
            ):

                return True

        cv2.imshow(
            "Authentication",
            frame
        )

        cv2.waitKey(1)

        #
        # AUTO CHANGE AFTER 15 SEC
        #

        if (
            time.time()
            - start_time
        ) >= 15:

            print(
                f"{challenge} SKIPPED"
            )

            return False
    
    def run_recognition(
    self,
    user_id
):

     print(
        "\nRECOGNITION STARTED"
    )

     print(
        "USER ID =",
        user_id
    )

    #
    # CAMERA STABILIZATION
    #

     frame = None

     for _ in range(10):

        temp = self.camera.read()

        if temp is not None:

            frame = temp

        time.sleep(0.1)

     if frame is None:

        print(
            "FRAME IS NONE"
        )

        return False

     face_data = (
        self.face_engine.analyze(
            frame
        )
    )

     print(
        "FACE DETECTED =",
        face_data.face_detected
    )

     if not face_data.face_detected:

        print(
            "NO FACE DETECTED"
        )

        return False

    #
    # LOAD ALL STORED EMBEDDINGS
    #

     embeddings = []

     faces_dir = Path(
        settings.EMBEDDINGS_DIR
    )

     old_path = (
        faces_dir /
        f"{user_id}.npy"
    )

     if old_path.exists():

        embeddings.append(
            np.load(old_path)
        )

     for i in (1, 2, 3):

        path = (
            faces_dir /
            f"{user_id}_{i}.npy"
        )

        print(
            "CHECKING:",
            path
        )

        if path.exists():

            embeddings.append(
                np.load(path)
            )

     print(
        "TOTAL EMBEDDINGS =",
        len(embeddings)
    )

     if len(embeddings) == 0:

        print(
            "USER NOT REGISTERED"
        )

        return False

    #
    # VERIFY AGAINST ALL EMBEDDINGS
    #

     best_distance = 999

     matched = False

     for stored_embedding in embeddings:

        result = (
            self.recognition_pipeline.verify(
                stored_embedding,
                face_data.face_crop
            )
        )

        print(
            "MATCH RESULT =",
            result
        )

        if result["distance"] < best_distance:

            best_distance = (
                result["distance"]
            )

        if result["matched"]:

            matched = True

     print(
        "BEST DISTANCE =",
        best_distance
    )

     if matched:

        success_frame = frame.copy()

        cv2.putText(
            success_frame,
            "AUTHENTICATED",
            (20, 60),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (0,255,0),
            3
        )

        cv2.imshow(
            "Authentication",
            success_frame
        )

        cv2.waitKey(3000)

        print(
            "RECOGNITION PASSED"
        )

        return True

     fail_frame = frame.copy()

     cv2.putText(
        fail_frame,
        "RECOGNITION FAILED",
        (20,60),
        cv2.FONT_HERSHEY_SIMPLEX,
        1,
        (0,0,255),
        3
    )

     cv2.imshow(
        "Authentication",
        fail_frame
    )

     cv2.waitKey(3000)

     print(
        "RECOGNITION FAILED"
    )

     return False
    
    def authenticate(
    self,
    user_id
):

     print(
        "\n========== WEBCAM AUTH =========="
    )

    #
    # STEP 1
    # PASSIVE
    #

     passive_passed = (
        self.run_passive()
    )

     if not passive_passed:

        print(
            "PASSIVE FAILED"
        )

        return False

     print(
        "PASSIVE PASSED"
    )

    #
    # SHOW STAGE CHANGE
    #

     stage_frame = np.zeros(
        (
            600,
            900,
            3
        ),
        dtype=np.uint8
    )

     cv2.putText(
        stage_frame,
        "PASSIVE PASSED",
        (100,250),
        cv2.FONT_HERSHEY_SIMPLEX,
        1.5,
        (0,255,0),
        4
    )

     cv2.putText(
        stage_frame,
        "ACTIVE LIVENESS STARTING",
        (50,350),
        cv2.FONT_HERSHEY_SIMPLEX,
        1,
        (255,255,0),
        3
    )

     cv2.imshow(
        "Authentication",
        stage_frame
    )

     cv2.waitKey(2000)

    #
    # STEP 2
    # ACTIVE
    #

     challenges = (
        self.challenge_manager
        .get_three_challenges()
    )

     print(
        "CHALLENGES:",
        challenges
    )

     passed_challenges = 0

     for challenge in challenges:

        success = (
            self.run_active(
                challenge
            )
        )

        if success:

            passed_challenges += 1

            print(
                f"{challenge} PASSED"
            )

        else:

            print(
                f"{challenge} FAILED"
            )

     print(
        f"PASSED CHALLENGES: "
        f"{passed_challenges}/3"
    )

     if passed_challenges < 3:

        print(
            "ACTIVE FAILED"
        )

        return False

     print(
        "ACTIVE PASSED"
    )

    #
    # SHOW ACTIVE PASSED SCREEN
    #

     active_frame = np.zeros(
        (
            600,
            900,
            3
        ),
        dtype=np.uint8
    )

     cv2.putText(
        active_frame,
        "ACTIVE PASSED",
        (120,250),
        cv2.FONT_HERSHEY_SIMPLEX,
        1.5,
        (0,255,0),
        4
    )

     cv2.putText(
        active_frame,
        "FACE RECOGNITION STARTING",
        (50,350),
        cv2.FONT_HERSHEY_SIMPLEX,
        1,
        (255,255,0),
        3
    )

     cv2.imshow(
        "Authentication",
        active_frame
    )

     cv2.waitKey(2000)

    #
    # STEP 3
    # RECOGNITION
    #

     recognized = (
        self.run_recognition(
            user_id
        )
    )

     if not recognized:

        print(
            "AUTH FAILED"
        )

        return False

    #
    # FINAL SUCCESS SCREEN
    #

     success_frame = np.zeros(
        (
            600,
            900,
            3
        ),
        dtype=np.uint8
    )

     cv2.putText(
        success_frame,
        "AUTH SUCCESS",
        (150,250),
        cv2.FONT_HERSHEY_SIMPLEX,
        1.5,
        (0,255,0),
        4
    )

     cv2.putText(
        success_frame,
        "USER VERIFIED",
        (180,350),
        cv2.FONT_HERSHEY_SIMPLEX,
        1,
        (255,255,255),
        3
    )

     cv2.imshow(
        "Authentication",
        success_frame
    )

     cv2.waitKey(3000)

     print(
        "\nAUTH SUCCESS"
    )

     return True