"""
silent_face_detector.py

Silent Face Anti-Spoofing detection for the browser-based WebSocket flow.

Key design decisions:
  - Receives the FULL decoded frame (not a pre-cropped face crop).
    RetinaFace inside AntiSpoofPredict.get_bbox() needs the full frame to
    detect the face bounding box before extracting multi-scale patches.
  - Models are loaded ONCE at startup and cached in memory. The original
    code calls _load_model() on every predict() call which takes ~1-2 s/
    frame. This version pre-loads both models into a dict at __init__().
  - Multi-scale fusion: runs both models (scale 2.7 and 4.0) and averages
    their softmax outputs before taking argmax.
  - Label 1 = REAL, Label 0 = FAKE (official Silent Face convention).
"""

import os
import sys
import time
from pathlib import Path

import cv2
import numpy as np
import torch
import torch.nn.functional as F

# -----------------------------------------------------------------------
# Path setup – add the Silent Face repo to sys.path so its `src` imports
# work as the original code expects.
# -----------------------------------------------------------------------
_REPO_ROOT = (
    Path(__file__).resolve().parent.parent.parent.parent
    / "storage/models/anti_spoof_models/silent_face_anti_spoofing"
)
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from src.anti_spoof_predict import AntiSpoofPredict, Detection
from src.generate_patches import CropImage
from src.utility import parse_model_name
from src.data_io import transform as trans
from src.model_lib.MiniFASNet import (
    MiniFASNetV1,
    MiniFASNetV2,
    MiniFASNetV1SE,
    MiniFASNetV2SE,
)

_MODEL_MAPPING = {
    "MiniFASNetV1":   MiniFASNetV1,
    "MiniFASNetV2":   MiniFASNetV2,
    "MiniFASNetV1SE": MiniFASNetV1SE,
    "MiniFASNetV2SE": MiniFASNetV2SE,
}

_MODELS_DIR = (
    _REPO_ROOT / "resources" / "anti_spoof_models"
)


# -----------------------------------------------------------------------
# Pre-loaded model cache
# -----------------------------------------------------------------------

def _get_kernel(h, w):
    return ((h + 15) // 16, (w + 15) // 16)


def _load_all_models(device: torch.device) -> list:
    """
    Load every .pth file once and return a list of
    { "model": nn.Module, "h": int, "w": int, "scale": float|None }
    """
    loaded = []
    for fname in sorted(os.listdir(_MODELS_DIR)):
        if not fname.endswith(".pth"):
            continue
        model_path = _MODELS_DIR / fname
        try:
            h, w, mtype, scale = parse_model_name(fname)
            kernel = _get_kernel(h, w)
            net = _MODEL_MAPPING[mtype](conv6_kernel=kernel).to(device)

            state = torch.load(str(model_path), map_location=device)
            # Handle DataParallel checkpoints
            first_key = next(iter(state))
            if "module." in first_key:
                from collections import OrderedDict
                new_state = OrderedDict(
                    (k[7:], v) for k, v in state.items()
                )
                net.load_state_dict(new_state)
            else:
                net.load_state_dict(state)

            net.eval()
            loaded.append(
                {
                    "model": net,
                    "h": h,
                    "w": w,
                    "scale": scale,
                    "name": fname,
                }
            )
            print(f"[SilentFace] Loaded model: {fname} (scale={scale})")
        except Exception as exc:
            print(f"[SilentFace] Failed to load {fname}: {exc}")
    return loaded


class SilentFaceDetector:
    """
    Multi-scale Silent Face Anti-Spoofing detector.

    Usage:
        result = detector.predict_full_frame(full_frame)
        # full_frame is the original BGR numpy array from the browser

    Returns:
        {
            "is_real":    bool,
            "label":      "REAL" | "FAKE",
            "confidence": float  (0-1, normalised per model avg),
            "speed":      float  (seconds)
        }
    """

    def __init__(self):
        self.device = torch.device(
            "cuda:0" if torch.cuda.is_available() else "cpu"
        )
        print(f"[SilentFace] Device: {self.device}")

        # Face detection (RetinaFace via Caffe DNN)
        self._detector = Detection()
        self._cropper = CropImage()

        # Pre-load all anti-spoof models once
        self._models = _load_all_models(self.device)

        # Transform: ToTensor only (Silent Face uses its own normalisation)
        self._transform = trans.Compose([trans.ToTensor()])

        print(f"[SilentFace] Ready. {len(self._models)} model(s) loaded.")

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def predict(self, full_frame: np.ndarray) -> dict:
        """
        Run multi-scale anti-spoofing on the FULL webcam frame.

        Parameters
        ----------
        full_frame : np.ndarray
            BGR image — the complete frame received from the browser,
            NOT a pre-cropped face patch.

        Returns
        -------
        dict with keys: is_real, label, confidence, speed
        """
        t0 = time.time()

        if full_frame is None or full_frame.size == 0:
            return self._result(False, 0.0, time.time() - t0)

        # Step 1 – convert to 3:4 portrait format required by the algorithm
        img = self._to_3x4(full_frame)

        # Step 2 – detect face bounding box
        try:
            bbox = self._detector.get_bbox(img)
        except Exception as exc:
            print(f"[SilentFace] bbox failed: {exc}")
            return self._result(False, 0.0, time.time() - t0)

        if bbox is None or len(bbox) < 4:
            print("[SilentFace] No face bbox found")
            return self._result(False, 0.0, time.time() - t0)

        # Step 3 – multi-scale fusion over all loaded models
        score_sum = np.zeros((1, 3))
        count = 0

        src_h, src_w = img.shape[:2]

        for entry in self._models:
            try:
                param = {
                    "org_img": img,
                    "bbox":    bbox,
                    "scale":   entry["scale"],
                    "out_w":   entry["w"],
                    "out_h":   entry["h"],
                    "crop":    entry["scale"] is not None,
                }
                patch = self._cropper.crop(**param)
                tensor = self._transform(patch).unsqueeze(0).to(self.device)

                with torch.no_grad():
                    out = entry["model"](tensor)
                    out = F.softmax(out, dim=1).cpu().numpy()

                score_sum += out
                count += 1

                print(
                    f"[SilentFace] {entry['name']} → "
                    f"real={out[0][1]:.3f} fake={out[0][0]:.3f}"
                )
            except Exception as exc:
                print(f"[SilentFace] model {entry['name']} error: {exc}")

        if count == 0:
            return self._result(False, 0.0, time.time() - t0)

        label = int(np.argmax(score_sum))
        confidence = float(score_sum[0][label] / count)
        is_real = label == 1

        elapsed = time.time() - t0
        print(
            f"[SilentFace] label={label} is_real={is_real} "
            f"conf={confidence:.3f} time={elapsed:.2f}s"
        )
        return self._result(is_real, confidence, elapsed)

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _to_3x4(img: np.ndarray) -> np.ndarray:
        """
        Crop and resize to 480×640 (w×h = 3:4 portrait ratio).
        Silent Face's RetinaFace detection was trained for this ratio.
        """
        h, w = img.shape[:2]
        target = 3 / 4  # width / height

        if abs(w / h - target) < 0.01:
            return cv2.resize(img, (480, 640), interpolation=cv2.INTER_AREA)

        if w / h > target:
            # Too wide → crop sides
            new_w = int(h * target)
            x0 = (w - new_w) // 2
            img = img[:, x0: x0 + new_w]
        else:
            # Too tall → crop top/bottom
            new_h = int(w / target)
            y0 = (h - new_h) // 2
            img = img[y0: y0 + new_h, :]

        return cv2.resize(img, (480, 640), interpolation=cv2.INTER_AREA)

    @staticmethod
    def _result(is_real: bool, confidence: float, speed: float) -> dict:
        return {
            "is_real":    is_real,
            "label":      "REAL" if is_real else "FAKE",
            "confidence": round(confidence, 4),
            "speed":      round(speed, 3),
        }
