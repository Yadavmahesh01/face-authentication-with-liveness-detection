import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

sys.path.append(str(ROOT))

sys.path.append(
    str(
        ROOT /
        "storage/models/anti_spoof_models/silent_face_anti_spoofing"
    )
)

from storage.models.anti_spoof_models.silent_face_anti_spoofing.src.anti_spoof_predict import (
    AntiSpoofPredict
)

model_test = AntiSpoofPredict(0)

print("ANTI SPOOF MODEL LOADED SUCCESSFULLY")