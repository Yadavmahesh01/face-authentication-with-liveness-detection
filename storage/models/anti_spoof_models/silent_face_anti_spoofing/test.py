# -*- coding: utf-8 -*-
# @Time : 20-6-9 下午3:06
# @Author : zhuying
# @Company : Minivision
# @File : test.py
# @Software : PyCharm

import os
import cv2
import numpy as np
import argparse
import warnings
import time

from src.anti_spoof_predict import AntiSpoofPredict
from src.generate_patches import CropImage
from src.utility import parse_model_name

warnings.filterwarnings('ignore')


# Use absolute path so this works regardless of which directory you run from
SAMPLE_IMAGE_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "images", "sample"
)

# Required ratio: width / height == 3/4  (portrait, narrower than tall)
REQUIRED_WIDTH_RATIO  = 3
REQUIRED_HEIGHT_RATIO = 4


def auto_convert_to_3x4(image):
    """
    Automatically converts ANY image to the required 3:4 (width:height) ratio
    using a center-crop strategy so no distortion occurs.

    Steps:
      1. If already 3:4 → return as-is.
      2. If wider than 3:4  → crop the left/right sides equally (keep center).
      3. If taller than 3:4 → crop the top/bottom sides equally (keep center).
      4. Resize to a standard 480×640 (w×h = 3×4 units) for consistency.
    """
    h, w = image.shape[:2]
    current_ratio = w / h          # current width-to-height ratio
    target_ratio  = 3 / 4         # required width-to-height ratio

    if abs(current_ratio - target_ratio) < 1e-6:
        # Already correct ratio — just resize to standard size
        converted = cv2.resize(image, (480, 640), interpolation=cv2.INTER_AREA)
        return converted, False

    if current_ratio > target_ratio:
        # Image is too WIDE → crop left and right sides
        new_w = int(h * target_ratio)
        x_start = (w - new_w) // 2
        cropped = image[:, x_start : x_start + new_w]
    else:
        # Image is too TALL → crop top and bottom
        new_h = int(w / target_ratio)
        y_start = (h - new_h) // 2
        cropped = image[y_start : y_start + new_h, :]

    # Resize to standard 480×640 (width=480, height=640)
    converted = cv2.resize(cropped, (480, 640), interpolation=cv2.INTER_AREA)
    return converted, True


def test(image_name, model_dir, device_id):
    model_test    = AntiSpoofPredict(device_id)
    image_cropper = CropImage()
    image_path    = os.path.join(SAMPLE_IMAGE_PATH, image_name)
    print("Loading:", image_path)

    # ── Load image ────────────────────────────────────────────────────────────
    image = cv2.imread(image_path)

    if image is None:
        print("\n[ERROR] Could not load image: '{}'".format(image_path))
        print("  -> File must be inside: {}".format(SAMPLE_IMAGE_PATH))
        print("  -> Available files:")
        for f in sorted(os.listdir(SAMPLE_IMAGE_PATH)):
            print("        ", f)
        return

    # ── Auto-convert to required 3:4 (width:height) ratio ────────────────────
    h, w = image.shape[:2]
    print("Original size  : {}w × {}h  (ratio w/h = {:.4f})".format(w, h, w/h))

    image, was_converted = auto_convert_to_3x4(image)

    nh, nw = image.shape[:2]
    if was_converted:
        print("Auto-converted : {}w x {}h  (ratio w/h = {:.4f}) [OK]".format(nw, nh, nw/nh))
    else:
        print("Size confirmed : {}w x {}h  (ratio w/h = {:.4f}) [OK]".format(nw, nh, nw/nh))

    # ── Detect face bounding box ──────────────────────────────────────────────
    image_bbox = model_test.get_bbox(image)

    # ── Run all anti-spoof models ─────────────────────────────────────────────
    prediction = np.zeros((1, 3))
    test_speed = 0

    for model_name in os.listdir(model_dir):
        h_input, w_input, model_type, scale = parse_model_name(model_name)
        param = {
            "org_img": image,
            "bbox":    image_bbox,
            "scale":   scale,
            "out_w":   w_input,
            "out_h":   h_input,
            "crop":    True,
        }
        if scale is None:
            param["crop"] = False

        img        = image_cropper.crop(**param)
        start      = time.time()
        prediction += model_test.predict(img, os.path.join(model_dir, model_name))
        test_speed += time.time() - start

    # ── Interpret and display result ──────────────────────────────────────────
    label = np.argmax(prediction)
    value = prediction[0][label] / 2

    if label == 1:
        print("Image '{}' is Real Face. Score: {:.2f}.".format(image_name, value))
        result_text = "RealFace Score: {:.2f}".format(value)
        color = (255, 0, 0)
    else:
        print("Image '{}' is Fake Face. Score: {:.2f}.".format(image_name, value))
        result_text = "FakeFace Score: {:.2f}".format(value)
        color = (0, 0, 255)

    print("Prediction cost {:.2f} s".format(test_speed))

    # ── Draw bounding box and label on result image ───────────────────────────
    cv2.rectangle(
        image,
        (image_bbox[0], image_bbox[1]),
        (image_bbox[0] + image_bbox[2], image_bbox[1] + image_bbox[3]),
        color, 2
    )
    cv2.putText(
        image,
        result_text,
        (image_bbox[0], image_bbox[1] - 5),
        cv2.FONT_HERSHEY_COMPLEX,
        0.5 * image.shape[0] / 1024,
        color
    )

    # ── Save result image ─────────────────────────────────────────────────────
    format_           = os.path.splitext(image_name)[-1]
    result_image_name = image_name.replace(format_, "_result" + format_)
    result_path       = os.path.join(SAMPLE_IMAGE_PATH, result_image_name)
    cv2.imwrite(result_path, image)
    print("Result saved to:", result_path)


if __name__ == "__main__":
    desc   = "test"
    parser = argparse.ArgumentParser(description=desc)
    parser.add_argument(
        "--device_id",
        type=int,
        default=0,
        help="which gpu id, [0/1/2/3]"
    )
    parser.add_argument(
        "--model_dir",
        type=str,
        default="./resources/anti_spoof_models",
        help="model directory used to test"
    )
    parser.add_argument(
        "--image_name",
        type=str,
        default="image_F1.jpg",
        help="image filename inside images/sample/ to test"
    )
    args = parser.parse_args()
    test(args.image_name, args.model_dir, args.device_id)
