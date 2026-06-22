"""
Test script for updated Silent-Face-Anti-Spoofing based passive liveness detection
"""

import cv2
import numpy as np
from pathlib import Path
import sys

# Add the project root to path
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from app.cv.passive.passive_pipeline import PassivePipeline
from app.cv.engine.face_analysis_engine import FaceAnalysisEngine


def test_with_webcam():
    """Test with live webcam feed"""
    print("\n" + "="*80)
    print("PASSIVE LIVENESS DETECTION TEST - WEBCAM MODE")
    print("="*80)
    print("\nInstructions:")
    print("  1. Show a REAL FACE to the camera")
    print("  2. Then show a PRINTED PHOTO or PHONE SCREEN")
    print("  3. Press ESC to exit")
    print("\nStarting webcam stream...\n")
    
    try:
        engine = FaceAnalysisEngine()
        pipeline = PassivePipeline()
        
        cap = cv2.VideoCapture(0)
        
        if not cap.isOpened():
            print("[ERROR] Could not open webcam")
            return False
        
        frame_count = 0
        
        while True:
            success, frame = cap.read()
            
            if not success:
                print("[ERROR] Failed to read frame from webcam")
                break
            
            frame_count += 1
            
            # Analyze face
            face_data = engine.analyze(frame)
            
            if face_data.face_detected:
                # Run passive liveness detection
                result = pipeline.verify(face_data.face_crop)
                
                # Color code: Green = REAL, Red = FAKE
                color = (0, 255, 0) if result["is_real"] else (0, 0, 255)
                label = result["label"]
                confidence = result["confidence"]
                speed = result.get("speed", 0)
                
                x1, y1, x2, y2 = face_data.bbox
                
                # Draw bounding box
                cv2.rectangle(frame, (x1, y1), (x2, y2), color, 3)
                
                # Draw result text
                text = f"{label} ({confidence:.2f})"
                cv2.putText(
                    frame,
                    text,
                    (x1, y1 - 10),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1.2,
                    color,
                    2
                )
                
                # Draw speed info
                speed_text = f"Speed: {speed:.2f}s"
                cv2.putText(
                    frame,
                    speed_text,
                    (20, 30),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (255, 255, 255),
                    2
                )
            else:
                cv2.putText(
                    frame,
                    "No face detected",
                    (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1,
                    (0, 0, 255),
                    2
                )
            
            # Add frame counter
            cv2.putText(
                frame,
                f"Frame: {frame_count}",
                (20, 70),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (255, 255, 255),
                2
            )
            
            cv2.imshow("Passive Liveness Detection - Updated", frame)
            
            key = cv2.waitKey(1) & 0xFF
            if key == 27:  # ESC key
                print("\n[INFO] Exiting...")
                break
        
        cap.release()
        cv2.destroyAllWindows()
        print(f"\n[SUCCESS] Test completed. Processed {frame_count} frames")
        return True
        
    except Exception as e:
        print(f"\n[ERROR] Exception occurred: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_with_image(image_path):
    """Test with a single image"""
    print("\n" + "="*80)
    print(f"PASSIVE LIVENESS DETECTION TEST - IMAGE MODE")
    print("="*80)
    print(f"Testing image: {image_path}\n")
    
    try:
        # Read image
        image = cv2.imread(image_path)
        if image is None:
            print(f"[ERROR] Could not load image: {image_path}")
            return False
        
        print(f"Image shape: {image.shape}")
        
        # Analyze face
        engine = FaceAnalysisEngine()
        face_data = engine.analyze(image)
        
        if not face_data.face_detected:
            print("[ERROR] No face detected in image")
            return False
        
        print(f"Face detected! Bbox: {face_data.bbox}")
        print(f"Face crop shape: {face_data.face_crop.shape}")
        
        # Run passive liveness detection
        pipeline = PassivePipeline()
        result = pipeline.verify(face_data.face_crop)
        
        print(f"\n[RESULT]")
        print(f"  Label: {result['label']}")
        print(f"  Is Real: {result['is_real']}")
        print(f"  Confidence: {result['confidence']:.4f}")
        print(f"  Speed: {result.get('speed', 'N/A')}s")
        
        # Visualize result
        frame = image.copy()
        color = (0, 255, 0) if result["is_real"] else (0, 0, 255)
        x1, y1, x2, y2 = face_data.bbox
        
        cv2.rectangle(frame, (x1, y1), (x2, y2), color, 3)
        text = f"{result['label']} ({result['confidence']:.2f})"
        cv2.putText(
            frame,
            text,
            (x1, y1 - 10),
            cv2.FONT_HERSHEY_SIMPLEX,
            1.2,
            color,
            2
        )
        
        cv2.imshow("Passive Liveness Detection Result", frame)
        print("\n[INFO] Press any key to close the window")
        cv2.waitKey(0)
        cv2.destroyAllWindows()
        
        return True
        
    except Exception as e:
        print(f"[ERROR] Exception occurred: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Test passive liveness detection"
    )
    parser.add_argument(
        "--image",
        type=str,
        default=None,
        help="Path to test image (optional, default is webcam)"
    )
    
    args = parser.parse_args()
    
    if args.image:
        test_with_image(args.image)
    else:
        test_with_webcam()
