# Silent-Face-Anti-Spoofing Implementation Diagram

## Complete Pipeline Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                     PASSIVE LIVENESS DETECTION PIPELINE                     │
│                     (Following GitHub Official Algorithm)                   │
└─────────────────────────────────────────────────────────────────────────────┘

                        INPUT: Face Image from Webcam
                                    │
                                    ▼
                    ┌───────────────────────────────┐
                    │   INPUT VALIDATION            │
                    │  - Check if image exists      │
                    │  - Check if image is valid    │
                    └───────────────────────────────┘
                                    │
                                    ▼
                    ┌───────────────────────────────┐
                    │  AUTO ASPECT RATIO CONVERSION │
                    │  3:4 (width:height) format    │
                    │  - Crop if too wide           │
                    │  - Crop if too tall           │
                    │  - Resize to 480×640          │
                    └───────────────────────────────┘
                                    │
                                    ▼
                    ┌───────────────────────────────┐
                    │  FACE DETECTION (RetinaFace)  │
                    │  - Extract face bbox          │
                    │  - [x, y, width, height]      │
                    └───────────────────────────────┘
                                    │
                    ┌───────────────┴────────────────┐
                    │                                │
                    ▼                                ▼
        ┌─────────────────────────┐      ┌─────────────────────────┐
        │  MODEL 1: Scale 2.7x    │      │  MODEL 2: Scale 4.0x    │
        │  MiniFASNetV2           │      │  MiniFASNetV1SE         │
        │                         │      │                         │
        │ 1. Parse model name     │      │ 1. Parse model name     │
        │    → scale = 2.7        │      │    → scale = 4.0        │
        │                         │      │                         │
        │ 2. Generate patch       │      │ 2. Generate patch       │
        │    - Expand bbox 2.7x   │      │    - Expand bbox 4.0x   │
        │    - Crop image         │      │    - Crop image         │
        │    - Resize to 80×80    │      │    - Resize to 80×80    │
        │                         │      │                         │
        │ 3. Run inference        │      │ 3. Run inference        │
        │    - Get prediction     │      │    - Get prediction     │
        │    [fake, real, ...]    │      │    [fake, real, ...]    │
        │                         │      │                         │
        └──────────┬──────────────┘      └──────────┬──────────────┘
                   │                                 │
                   │    (Parallel Processing)        │
                   │                                 │
                   └────────────┬────────────────────┘
                                │
                                ▼
                    ┌───────────────────────────────┐
                    │  AGGREGATE PREDICTIONS        │
                    │  prediction_sum = pred1 +     │
                    │                    pred2      │
                    └───────────────────────────────┘
                                │
                                ▼
                    ┌───────────────────────────────┐
                    │  CALCULATE LABEL              │
                    │  label = argmax(prediction)   │
                    │  0 = FAKE                     │
                    │  1 = REAL                     │
                    └───────────────────────────────┘
                                │
                                ▼
                    ┌───────────────────────────────┐
                    │  NORMALIZE CONFIDENCE         │
                    │  confidence = sum[label] /    │
                    │               num_models      │
                    │  Range: 0.0 to 1.0            │
                    └───────────────────────────────┘
                                │
                                ▼
        ┌───────────────────────────────────────────────┐
        │  OUTPUT RESULT                                │
        │  {                                            │
        │    'is_real': True/False,                    │
        │    'label': 'REAL'/'FAKE',                   │
        │    'confidence': 0.85,                       │
        │    'speed': 0.15                             │
        │  }                                            │
        └───────────────────────────────────────────────┘
```

## File Interaction Diagram

```
┌──────────────────────────────────────────────────────────────┐
│                    APPLICATION CODE                          │
│                                                              │
│  from app.cv.passive.passive_pipeline import PassivePipeline│
│  pipeline = PassivePipeline()                               │
│  result = pipeline.verify(face_crop)                        │
└──────────────────────────────────────────────────────────────┘
                            │
                            │ (calls)
                            ▼
┌──────────────────────────────────────────────────────────────┐
│  app/cv/passive/passive_pipeline.py                         │
│  ───────────────────────────────────────────────────────────│
│  class PassivePipeline:                                     │
│      def __init__(self):                                    │
│          self.detector = SilentFaceDetector()               │
│                                                              │
│      def verify(self, face_crop):                           │
│          return self.detector.predict(face_crop)            │
└──────────────────────────────────────────────────────────────┘
                            │
                            │ (uses)
                            ▼
┌──────────────────────────────────────────────────────────────┐
│  app/cv/passive/silent_face_detector.py  [UPDATED ✅]        │
│  ───────────────────────────────────────────────────────────│
│  class SilentFaceDetector:                                  │
│      - auto_convert_to_3x4()      [NEW]                    │
│      - predict()                  [REWRITTEN]              │
│                                                              │
│  Components Used:                                           │
│  1. AntiSpoofPredict (face detection + inference)          │
│  2. CropImage (patch generation)                           │
│  3. parse_model_name (model metadata extraction)           │
└──────────────────────────────────────────────────────────────┘
                            │
          ┌─────────────────┼─────────────────┐
          │                 │                 │
          ▼                 ▼                 ▼
┌──────────────────┐  ┌──────────────────┐  ┌──────────────────────────┐
│ AntiSpoofPredict │  │   CropImage      │  │  parse_model_name()      │
│ (from GitHub)    │  │  (from GitHub)   │  │  (from GitHub)           │
├──────────────────┤  ├──────────────────┤  ├──────────────────────────┤
│ - Detection()    │  │ - crop()         │  │ Parses filename:         │
│   class with     │  │   generates      │  │ "2.7_80x80_MiniFASNetV2" │
│   RetinaFace     │  │   patches at     │  │ →                        │
│   detector       │  │   different      │  │ h=80, w=80, scale=2.7   │
│                  │  │   scales         │  │                          │
│ - predict()      │  │                  │  │                          │
│   runs inference │  │                  │  │                          │
└──────────────────┘  └──────────────────┘  └──────────────────────────┘
          │                 │                        │
          │                 │                        │
          └─────────────────┴────────────────────────┘
                            │
                            ▼
          ┌──────────────────────────────────┐
          │ STORED MODELS DIRECTORY          │
          ├──────────────────────────────────┤
          │ storage/models/anti_spoof_models/│
          │ silent_face_anti_spoofing/       │
          │ resources/anti_spoof_models/     │
          │                                  │
          │ - 2.7_80x80_MiniFASNetV2.pth    │
          │ - 4_0_0_80x80_MiniFASNetV1SE.pth│
          │                                  │
          │ - deploy.prototxt  (RetinaFace) │
          │ - Widerface-RetinaFace.caffemodel
          └──────────────────────────────────┘
```

## Data Flow Diagram

```
INPUT: face_crop (numpy array)
    │
    ├─ shape: (height, width, 3)
    ├─ dtype: uint8
    └─ range: 0-255
                │
                ▼
        ┌─────────────────────┐
        │ Validation          │
        │ - Not None          │
        │ - Not empty         │
        └─────────────────────┘
                │
                ▼
        ┌─────────────────────┐
        │ 3:4 Conversion      │
        │ Input: Original     │
        │ Output: 480×640     │
        └─────────────────────┘
                │
                ▼
        ┌─────────────────────┐
        │ Face Detection      │
        │ Input: 480×640 img  │
        │ Output: bbox        │
        │ [x, y, w, h]        │
        └─────────────────────┘
                │
        ┌───────┴───────┐
        │               │
        ▼               ▼
    ┌──────────┐   ┌──────────┐
    │ Model 1  │   │ Model 2  │
    │ Scale2.7 │   │ Scale4.0 │
    │          │   │          │
    │ Input:   │   │ Input:   │
    │ 80×80    │   │ 80×80    │
    │          │   │          │
    │ Output:  │   │ Output:  │
    │ [p0,p1]  │   │ [p0,p1]  │
    └──────────┘   └──────────┘
        │               │
        └───────┬───────┘
                │
                ▼
        ┌──────────────────────┐
        │ Aggregate Results    │
        │ sum1 = [p0, p1]      │
        │ sum2 = [p0, p1]      │
        │ total = sum1 + sum2  │
        └──────────────────────┘
                │
                ▼
        ┌──────────────────────┐
        │ Final Classification │
        │ label = argmax(total)│
        │ 0 = FAKE             │
        │ 1 = REAL             │
        └──────────────────────┘
                │
                ▼
        ┌──────────────────────┐
        │ Confidence Score     │
        │ conf = total[label]/ │
        │        num_models    │
        │ range: 0.0 - 1.0     │
        └──────────────────────┘
                │
                ▼
        OUTPUT: Dictionary
        ├─ is_real: bool
        ├─ label: "REAL"/"FAKE"
        ├─ confidence: float
        └─ speed: float
```

## Class Hierarchy

```
from src.anti_spoof_predict import AntiSpoofPredict

┌─────────────────────────────────────┐
│ Detection (Base Class)              │
│ ──────────────────────────────────  │
│ - __init__()                        │
│ - get_bbox(img)                     │
│   → Uses RetinaFace detector        │
└────────────────┬────────────────────┘
                 │
                 │ (inherits)
                 ▼
┌─────────────────────────────────────┐
│ AntiSpoofPredict (extends Detection)│
│ ──────────────────────────────────  │
│ - _load_model(model_path)           │
│ - predict(img, model_path)          │
│   → Runs inference on image         │
└─────────────────────────────────────┘
         │
         │ (used by)
         ▼
┌─────────────────────────────────────┐
│ SilentFaceDetector [OUR CLASS]       │
│ ──────────────────────────────────  │
│ - __init__()                        │
│ - auto_convert_to_3x4(image)        │
│ - predict(face_crop)                │
│   └─ Returns: {is_real, label,      │
│              confidence, speed}     │
└─────────────────────────────────────┘
         │
         │ (used by)
         ▼
┌─────────────────────────────────────┐
│ PassivePipeline                     │
│ ──────────────────────────────────  │
│ - __init__()                        │
│ - verify(face_crop)                 │
│   └─ Calls SilentFaceDetector       │
└─────────────────────────────────────┘
         │
         │ (used by)
         ▼
┌─────────────────────────────────────┐
│ Application Code                    │
│ (Authentication Service, etc.)      │
└─────────────────────────────────────┘
```

## Model Processing Order

```
Directory: storage/models/anti_spoof_models/
          silent_face_anti_spoofing/
          resources/anti_spoof_models/

Files (sorted alphabetically):
┌─────────────────────────────────────────┐
│ 1. 2.7_80x80_MiniFASNetV2.pth          │
│    ├─ Scale: 2.7x                      │
│    ├─ Output size: 80×80               │
│    ├─ Model Type: MiniFASNetV2         │
│    └─ Processes: face patches at 2.7x  │
│                                        │
│ 2. 4_0_0_80x80_MiniFASNetV1SE.pth      │
│    ├─ Scale: 4.0x                      │
│    ├─ Output size: 80×80               │
│    ├─ Model Type: MiniFASNetV1SE       │
│    └─ Processes: face patches at 4.0x  │
│                                        │
│ Detection Models (in resources/        │
│                detection_model/):      │
│ - deploy.prototxt (RetinaFace)         │
│ - Widerface-RetinaFace.caffemodel      │
└─────────────────────────────────────────┘

Processing Flow:
┌─────────────┐
│ Input Image │
└──────┬──────┘
       │
       ├─────────────────────────────────┐
       │                                 │
       ▼                                 ▼
    [Model 1: 2.7x]              [Model 2: 4.0x]
    Prediction: [0.1, 0.9]       Prediction: [0.05, 0.95]
       │                                 │
       └────────────┬────────────────────┘
                    │
                    ▼
            Sum: [0.15, 1.85]
                    │
                    ▼
            argmax = 1 (REAL)
                    │
                    ▼
            confidence = 1.85 / 2 = 0.925
```

## State Transition Diagram

```
┌──────────────────┐
│ NOT_INITIALIZED  │
└────────┬─────────┘
         │
         │ __init__()
         ▼
┌──────────────────┐
│ INITIALIZED      │
│ - Predictor ready
│ - Cropper ready  │
└────────┬─────────┘
         │
         │ predict()
         ▼
┌──────────────────┐
│ VALIDATING INPUT │
└────────┬─────────┘
         │
         ├─ [Invalid] ─► RETURN ERROR
         │
         │ [Valid]
         ▼
┌──────────────────────┐
│ CONVERTING ASPECT    │
│ RATIO               │
└────────┬─────────────┘
         │
         ▼
┌──────────────────────┐
│ DETECTING FACE       │
└────────┬─────────────┘
         │
         ├─ [Not found] ─► RETURN ERROR
         │
         │ [Found]
         ▼
┌──────────────────────┐
│ PROCESSING MODELS    │
│ (Multi-scale)       │
└────────┬─────────────┘
         │
         ├─ Model 1 ─► Inference
         │
         ├─ Model 2 ─► Inference
         │
         ▼
┌──────────────────────┐
│ AGGREGATING RESULTS  │
└────────┬─────────────┘
         │
         ▼
┌──────────────────────┐
│ CALCULATING LABEL    │
└────────┬─────────────┘
         │
         ▼
┌──────────────────────┐
│ NORMALIZING CONFIDENCE
└────────┬─────────────┘
         │
         ▼
┌──────────────────────┐
│ RETURNING RESULT     │
│ {is_real, label,    │
│  confidence, speed}  │
└──────────────────────┘
```

---

This diagram set shows:
1. **Complete Pipeline** - How data flows through the system
2. **File Interactions** - Which components talk to each other
3. **Data Flow** - What transformations happen at each step
4. **Class Hierarchy** - How classes relate
5. **Model Processing** - How models are loaded and used
6. **State Transitions** - What happens during prediction

All components follow the official Silent-Face-Anti-Spoofing algorithm from GitHub.
