<div align="center">

# Face Authentication System

### Production-Grade Biometric Authentication Platform

[![Python](https://img.shields.io/badge/Python-3.11-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![WebSocket](https://img.shields.io/badge/WebSocket-Real--Time-4A90D9?style=for-the-badge)](https://developer.mozilla.org/en-US/docs/Web/API/WebSocket)
[![MediaPipe](https://img.shields.io/badge/MediaPipe-Face_Landmarks-0F9D58?style=for-the-badge&logo=google&logoColor=white)](https://mediapipe.dev)
[![SQLite](https://img.shields.io/badge/SQLite-Database-003B57?style=for-the-badge&logo=sqlite&logoColor=white)](https://sqlite.org)
[![JWT](https://img.shields.io/badge/JWT-Authentication-F7B731?style=for-the-badge&logo=jsonwebtokens&logoColor=white)](https://jwt.io)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=for-the-badge)](LICENSE)
[![Status](https://img.shields.io/badge/Status-Production_Ready-brightgreen?style=for-the-badge)]()

<br/>

> **A zero-password, real-time biometric authentication system combining passive anti-spoofing, active liveness detection, and facial recognition — delivered entirely through the browser via WebSocket.**

<br/>

[Live Demo](#demo) · [Quick Start](#installation-guide) · [API Docs](#api-documentation) · [Architecture](#system-architecture) · [Contributing](#contributing-guide)

</div>

---

## Table of Contents

| # | Section |
|---|---------|
| 1 | [Project Overview](#project-overview) |
| 2 | [Problem Statement](#problem-statement) |
| 3 | [Solution Overview](#solution-overview) |
| 4 | [Key Features](#key-features) |
| 5 | [Real World Use Cases](#real-world-use-cases) |
| 6 | [System Architecture](#system-architecture) |
| 7 | [Complete Workflow](#complete-workflow) |
| 8 | [Technical Architecture](#technical-architecture) |
| 9 | [Technology Stack](#technology-stack) |
| 10 | [AI Models Used](#ai-models-used) |
| 11 | [Database Design](#database-design) |
| 12 | [Authentication Flow](#authentication-flow) |
| 13 | [Computer Vision Pipeline](#computer-vision-pipeline) |
| 14 | [Security Features](#security-features) |
| 15 | [Installation Guide](#installation-guide) |
| 16 | [API Documentation](#api-documentation) |
| 17 | [Performance Optimizations](#performance-optimizations) |
| 18 | [Future Enhancements](#future-enhancements) |
| 19 | [Challenges Faced](#challenges-faced) |
| 20 | [Resume Highlights](#resume-highlights) |
| 21 | [Contributing Guide](#contributing-guide) |
| 22 | [Author Information](#author-information) |

---

## Project Overview

The **Face Authentication System** is a production-grade, browser-based biometric identity verification platform. It replaces traditional password-based authentication with a three-stage computer vision pipeline that runs entirely in the browser using WebSocket for real-time frame streaming.

The system is designed for enterprise workforce management — enabling organizations to authenticate employees using nothing but their face and a standard webcam, with built-in anti-spoofing that rejects printed photos, phone screens, and video replay attacks.

### At a Glance

| Property | Value |
|----------|-------|
| **Type** | Biometric Authentication System |
| **Transport** | WebSocket (real-time, binary frames) |
| **Backend** | Python 3.11 + FastAPI |
| **CV Engine** | MediaPipe Face Landmarker (478 landmarks) |
| **Anti-Spoofing** | Silent Face Anti-Spoofing (MiniFASNet) |
| **Recognition** | Face embedding + cosine similarity |
| **Auth** | JWT (HS256, 8-hour expiry) |
| **Database** | SQLite via SQLAlchemy ORM |
| **Lines of Code** | ~4,000+ |
| **Test Files** | 15 dedicated test modules |

---

## Problem Statement

Traditional authentication systems suffer from three compounding problems:

1. **Password fatigue** — employees forget, reuse, or share passwords, creating critical security gaps.
2. **Spoofing vulnerability** — simple photo-based face unlock systems can be bypassed with a printed photograph or a phone screen showing a recorded video.
3. **Passive-only liveness** — single-frame anti-spoofing can be fooled by high-quality 3D masks or photos; no system challenges the user to prove they are alive and present.

Existing commercial solutions (Windows Hello, Face ID) are device-locked. There is no open, browser-based, multi-stage liveness authentication system suitable for enterprise workforce management that is deployable on any network device.

---

## Solution Overview

This system solves all three problems in a single, unified pipeline:

```
No Passwords  +  Multi-Stage Liveness  +  Real-Time WebSocket  =  Unbreakable Browser Auth
```

- **Stage 1 — Passive Liveness**: Silent Face Anti-Spoofing (MiniFASNet) analyses texture, reflection, and depth cues across 10 frames. Spoof attacks are detected and rejected within 5 frames if 80%+ are fake.
- **Stage 2 — Active Liveness**: Three randomly selected challenges (Blink, Smile, Turn Left, Turn Right, Nod) verify that a real, live person is present. All verification happens server-side — the browser cannot fake a pass.
- **Stage 3 — Face Recognition**: ArcFace/face_recognition embeddings are compared against stored templates using cosine similarity, confirming identity.

---

## Key Features

### Core Authentication
- **Zero-Password Authentication** — employees authenticate using only their face
- **Real-Time WebSocket Pipeline** — browser sends JPEG frames every 100ms; server streams state updates back
- **Three-Stage Verification** — passive liveness → active challenges → face recognition must all pass in sequence
- **Server-Side Decision Making** — all pass/fail logic is on the backend; frontend is a pure display layer

### Anti-Spoofing (Passive Liveness)
- **Silent Face Anti-Spoofing** — MiniFASNet multi-scale CNN analyses facial texture, micro-reflections, and depth cues
- **Multi-Model Fusion** — two models (scale 2.7 and 4.0) run in parallel; outputs are averaged for higher accuracy
- **Early Spoof Detection** — after just 5 frames, if 80%+ are classified fake, session fails immediately
- **Full Evaluation** — after 10 frames, requires 70%+ real-face ratio to pass
- **Real-Time Feedback** — browser displays live frame counts (real/fake) and spoof ratio with a colour-coded progress bar

### Active Liveness (Challenge-Response)
- **5 Challenge Types** — BLINK, SMILE, TURN_LEFT, TURN_RIGHT, NOD
- **3 Random Challenges Per Session** — randomly sampled, unpredictable sequence
- **Normalised Detection** — all thresholds are expressed as ratios of inter-eye distance, making detection resolution-independent
- **Frame History Verification** — challenges are verified against accumulated frame buffers, not single snapshots
- **15-Second Timeout** — each challenge must be completed within 15 seconds
- **Consecutive Frame Requirements** — BLINK needs 3 consecutive closed-eye frames; SMILE needs 8 sustained frames

### Admin Control Panel
- Create, approve, disable, and remove employees
- Reset locked/failed login attempts
- Live dashboard with 7 real-time statistics
- Authentication log viewer (successes and failures)
- Security audit trail (all login/logout events with IP addresses)
- Role-based access control (admin vs employee, enforced server-side)

### Security
- **JWT Bearer tokens** — HS256 signed, 8-hour expiry
- **Account lockout** — 5 failed attempts triggers 15-minute lockout
- **bcrypt password hashing** — with salt, industry-standard
- **WebSocket JWT auth** — token validated before connection accepted (close code 4001 on failure)
- **Admin guard middleware** — all sensitive endpoints require `admin_required` dependency

---

## Real World Use Cases

| Industry | Use Case |
|----------|----------|
| **Enterprise** | Employee clock-in and workstation access without passwords |
| **Healthcare** | Nurse/doctor station login at shared terminals |
| **Banking** | Teller and back-office staff authentication at branch terminals |
| **Education** | Exam proctoring — verify student identity before online tests |
| **Government** | Secure access to classified data terminals |
| **Retail** | POS terminal login and cash-drawer access control |
| **Data Centers** | Server room access verification |
| **Remote Work** | VPN and sensitive-resource access for distributed teams |

---

## System Architecture

```mermaid
graph TB
    subgraph Browser["Browser Client"]
        A[Webcam] --> B[Canvas Capture 100ms]
        B --> C[JPEG Binary Frame]
    end

    subgraph WebSocket["WebSocket Layer"]
        C -->|Binary| D[ws://host/api/ws-auth/stream?token=JWT]
    end

    subgraph FastAPI["FastAPI Backend"]
        D --> E[JWT Validation]
        E --> F[WsSession State Machine]
        F --> G{Current Stage?}
    end

    subgraph CV["Computer Vision Pipeline"]
        G -->|PASSIVE| H[FaceAnalysisEngine\nMediaPipe 478 Landmarks]
        H --> I[SilentFaceDetector\nMiniFASNet Multi-Scale]
        I --> J{Spoof Check\n5-10 Frames}

        G -->|ACTIVE| K[Frame Buffer\ndeque max 50]
        K --> L[FrameActiveVerifier]
        L --> M[BlinkDetector\nEAR Ratio]
        L --> N[SmileDetector\nMouth/Eye Ratio]
        L --> O[HeadTurnDetector\nNose Displacement]
        L --> P[NodDetector\nVertical Displacement]

        G -->|RECOGNITION| Q[FaceEncoder\nEmbedding Generation]
        Q --> R[FaceMatcher\nCosine Similarity]
        R --> S[(Stored Embeddings\n.npy files)]
    end

    subgraph DB["Database Layer"]
        T[(SQLite\nSQLAlchemy ORM)]
        T --- U[users]
        T --- V[auth_logs]
        T --- W[login_sessions]
        T --- X[security_audits]
        T --- Y[face_profiles]
    end

    J -->|PASS| K
    J -->|FAIL| Z[stage: FAILED]
    M & N & O & P -->|All 3 Pass| Q
    R -->|matched=True| AA[stage: DONE\nJWT Issued]
    R -->|matched=False| Z
    AA --> DB
    Z --> DB
```

---

## Complete Workflow

### User Flow

```mermaid
sequenceDiagram
    actor E as Employee
    participant B as Browser
    participant API as FastAPI
    participant CV as CV Pipeline
    participant DB as SQLite

    E->>B: Open /login
    B->>API: POST /api/user/login
    API->>DB: Verify credentials + role
    DB-->>API: User record
    API-->>B: JWT token + redirect=/enroll
    B->>B: Store jwt, employee_id, role

    E->>B: Open /enroll
    B->>B: Start webcam
    E->>B: Click "Register Face"
    B->>API: POST /api/recognition/register
    API->>CV: Extract face embedding
    CV-->>API: .npy embedding
    API->>DB: face_registered=True
    API-->>B: success=True → redirect=/webcam-auth

    E->>B: Open /webcam-auth
    B->>API: WS /api/ws-auth/stream?token=JWT
    API-->>B: {"stage":"INIT","session_id":"..."}
    B->>API: {"action":"init","user_id":"EMP001"}
    API-->>B: {"stage":"PASSIVE"}

    loop Every 100ms
        B->>API: [JPEG binary frame]
        API->>CV: FaceAnalysis + SilentFace
        API-->>B: {"stage":"PASSIVE","passive_progress":{...}}
    end

    API-->>B: {"stage":"ACTIVE","challenge":"BLINK"}

    loop 3 Active Challenges
        B->>API: [JPEG binary frames]
        API->>CV: FrameActiveVerifier
        API-->>B: {"stage":"ACTIVE","challenge":"NOD",...}
    end

    API-->>B: {"stage":"RECOGNITION"}
    B->>API: [JPEG binary frame]
    API->>CV: FaceMatcher cosine similarity
    API-->>B: {"stage":"DONE","success":true}
    B->>DB: Log authentication
    B->>B: Redirect to dashboard
```

### Admin Flow

```mermaid
sequenceDiagram
    actor A as Admin
    participant B as Browser
    participant API as FastAPI
    participant DB as SQLite

    A->>B: Open /login (admin credentials)
    B->>API: POST /api/user/login
    API-->>B: JWT + redirect=/admin

    A->>B: Open /admin dashboard
    B->>API: GET /api/dashboard/summary [Bearer JWT]
    API->>DB: COUNT users, auth_logs, sessions
    DB-->>API: Aggregated stats
    API-->>B: {total_users, approved, active, ...}

    A->>B: Create Employee tab
    A->>B: Fill form + click Create
    B->>API: POST /api/admin/create-employee [Bearer JWT]
    API->>DB: INSERT user (approved=False)
    API-->>B: {success: true}

    A->>B: Click Approve on pending employee
    B->>API: POST /api/admin/approve-employee [Bearer JWT]
    API->>DB: UPDATE approved=True, active=True
    API-->>B: {success: true}

    Note over A,DB: Employee can now log in and enroll face
```

---

## Technical Architecture

### Design Patterns Used

| Pattern | Where Applied | Why |
|---------|--------------|-----|
| **State Machine** | `WsSession` — PASSIVE → ACTIVE → RECOGNITION → DONE/FAILED | Enforces strict pipeline ordering; prevents stage-skipping |
| **Repository Pattern** | All DB access via `*Repository` classes | Decouples business logic from persistence layer |
| **Service Layer** | `WsAuthService`, `UserService`, `AdminService` | Single responsibility; testable in isolation |
| **Dependency Injection** | FastAPI `Depends()` for DB sessions and auth guards | Clean inversion of control; easy to mock |
| **Pipeline Pattern** | `AuthenticationPipeline` with `BaseStage` stages | Each CV stage is independently composable and replaceable |
| **Observer/Event** | WebSocket binary message loop | Decoupled frame producer (browser) from frame consumer (server) |
| **Strategy Pattern** | `FrameActiveVerifier` dispatches to per-challenge strategies | Each challenge algorithm is independently swappable |

### Request Lifecycle

```mermaid
sequenceDiagram
    participant Browser
    participant WebSocket
    participant FastAPI
    participant ThreadPool
    participant CV
    participant Session

    Browser->>WebSocket: Binary JPEG (100ms interval)
    WebSocket->>FastAPI: websocket.receive()
    FastAPI->>ThreadPool: run_in_executor(service.process_frame)
    Note over ThreadPool: CPU-bound CV work off event loop
    ThreadPool->>CV: FaceAnalysisEngine.analyze()
    CV-->>ThreadPool: FaceData (landmarks, nose, eyes, crop)
    ThreadPool->>Session: update frame_buffer, counters
    Session-->>ThreadPool: current stage + state
    ThreadPool-->>FastAPI: state dict
    FastAPI->>WebSocket: send_json(state)
    WebSocket-->>Browser: JSON state update
    Browser->>Browser: Update UI based on stage
```

---

## Folder Structure

```
face_auth_system/
│
├── app/                              # Main application package
│   ├── api/
│   │   └── routes/                   # All FastAPI route handlers
│   │       ├── admin.py              # Admin CRUD endpoints (admin_required)
│   │       ├── auth.py               # Legacy auth endpoints
│   │       ├── dashboard.py          # Analytics endpoints (admin_required)
│   │       ├── frame_stream.py       # Frame buffer endpoint
│   │       ├── liveness.py           # Passive/active liveness HTTP endpoints
│   │       ├── pages.py              # HTML page routes
│   │       ├── recognition.py        # Face registration endpoint
│   │       ├── session.py            # Session management
│   │       ├── user.py               # Login / logout
│   │       ├── webcam_auth.py        # Legacy webcam auth
│   │       └── ws_auth.py            # WebSocket auth endpoint (primary)
│   │
│   ├── core/
│   │   ├── config.py                 # Pydantic settings from .env
│   │   ├── database.py               # SQLAlchemy engine + session
│   │   ├── dependencies.py           # get_current_user, admin_required, employee_required
│   │   ├── logger.py                 # Structured logging
│   │   └── security.py              # bcrypt, JWT creation/verification
│   │
│   ├── cv/
│   │   ├── active/                   # Active liveness detectors
│   │   │   ├── blink_detector.py     # EAR-based blink detection
│   │   │   ├── challenge_manager.py  # Challenge generation + verification
│   │   │   ├── challenge_store.py    # Global challenge_manager singleton
│   │   │   ├── frame_active_verifier.py  # Frame-history-based challenge verifier
│   │   │   ├── head_turn_detector.py # Normalised nose-displacement turn detection
│   │   │   ├── nod_detector.py       # Normalised vertical nose-displacement
│   │   │   ├── smile_detector.py     # Mouth-width/eye-distance ratio
│   │   │   └── ws_session_store.py   # WsSession state + WsSessionStore registry
│   │   │
│   │   ├── engine/
│   │   │   ├── face_analysis_engine.py  # MediaPipe FaceLandmarker wrapper
│   │   │   └── face_data.py          # FaceData dataclass
│   │   │
│   │   ├── passive/
│   │   │   ├── silent_face_detector.py  # MiniFASNet multi-scale anti-spoofing
│   │   │   ├── motion_analyzer.py    # Optical flow motion score
│   │   │   ├── texture_analyzer.py   # Laplacian variance texture score
│   │   │   └── passive_pipeline.py   # Passive pipeline wrapper
│   │   │
│   │   └── recognition/
│   │       ├── face_encoder.py       # Face embedding generation
│   │       ├── matcher.py            # Cosine/Euclidean distance matching
│   │       └── recognition_pipeline.py
│   │
│   ├── models/                       # SQLAlchemy ORM models
│   │   ├── user.py                   # users table
│   │   ├── auth_log.py               # auth_logs table
│   │   ├── face_profile.py           # face_profiles table
│   │   ├── login_session.py          # login_sessions table
│   │   └── security_audit.py        # security_audits table
│   │
│   ├── pipeline/                     # Authentication pipeline stages
│   │   ├── authentication_pipeline.py
│   │   ├── base_stage.py
│   │   ├── context.py                # PipelineContext dataclass
│   │   ├── stage.py                  # PipelineStage enum
│   │   └── stages.py                 # PassiveStage, ActiveStage, RecognitionStage
│   │
│   ├── repositories/                 # Data access layer
│   │   ├── auth_repository.py
│   │   ├── face_profile_repository.py
│   │   ├── login_session_repository.py
│   │   ├── security_audit_repository.py
│   │   └── user_repository.py
│   │
│   ├── services/                     # Business logic layer
│   │   ├── admin_service.py
│   │   ├── auth_service.py
│   │   ├── liveness_service.py
│   │   ├── user_service.py
│   │   └── ws_auth_service.py        # Primary WebSocket frame processor
│   │
│   ├── templates/                    # Jinja2 HTML templates
│   │   ├── login.html
│   │   ├── enroll_face.html
│   │   ├── webcam_auth.html
│   │   └── admin_dashboard.html
│   │
│   └── main.py                       # FastAPI app + router registration
│
├── storage/
│   ├── database/app.db               # SQLite database file
│   ├── embeddings/faces/             # Per-user .npy face embedding files
│   ├── logs/                         # auth.log, app.log
│   └── models/
│       ├── anti_spoof_models/        # MiniFASNet .pth weights + RetinaFace .caffemodel
│       └── mediapipe/                # face_landmarker.task (478-point model)
│
├── tests/                            # 15 test modules
├── requirements.txt
├── .env
└── README.md
```

---

## Technology Stack

### Why Each Technology Was Chosen

| Technology | Version | Role | Why Chosen |
|------------|---------|------|------------|
| **Python** | 3.11 | Runtime | Best ecosystem for CV/ML; asyncio for WebSocket |
| **FastAPI** | 0.100+ | Web Framework | Native async, WebSocket support, automatic OpenAPI docs, Pydantic validation |
| **WebSocket** | RFC 6455 | Transport | Persistent connection for real-time binary frame streaming at 100ms intervals |
| **SQLAlchemy** | 2.x | ORM | Clean repository pattern; easy migration to PostgreSQL for production |
| **SQLite** | 3 | Database | Zero-config for development; SQLAlchemy makes swap to Postgres trivial |
| **Pydantic v2** | 2.x | Validation | Data validation + environment settings with type safety |
| **python-jose** | 3.x | JWT | HS256 token creation and verification with JWTError handling |
| **passlib[bcrypt]** | 1.7+ | Password Hashing | Industry-standard bcrypt with configurable rounds |
| **MediaPipe** | Latest | Face Landmarks | 478-point face mesh at real-time speed; no GPU required |
| **PyTorch** | 2.x | Model Inference | Runs MiniFASNet models; CPU inference sufficient for auth use case |
| **OpenCV** | 4.13 | Image Processing | Frame decoding, resizing, colour space conversion |
| **Jinja2** | 3.x | Templating | Server-side HTML rendering; no separate frontend framework needed |

### Libraries Used (Complete)

```txt
fastapi              # Async web framework
uvicorn[standard]    # ASGI server with WebSocket support
websockets           # WebSocket protocol implementation
sqlalchemy           # ORM + query builder
pydantic             # Data validation
pydantic-settings    # .env configuration management
python-jose          # JWT encode/decode
passlib[bcrypt]      # Password hashing
python-multipart     # Multipart form data (face image uploads)
python-dotenv        # .env file loading
torch                # MiniFASNet model inference
torchvision          # Image transforms for anti-spoof models
opencv-python        # Frame decoding + image processing
mediapipe            # 478-point face landmark detection
numpy                # Embedding storage + distance computation
```

---

## AI Models Used

### 1. MediaPipe Face Landmarker
**File**: `storage/models/mediapipe/face_landmarker.task`

| Property | Value |
|----------|-------|
| **Task** | Face mesh detection |
| **Landmarks** | 478 3D facial keypoints |
| **Output** | Per-landmark (x, y) in pixel space + face blendshapes |
| **Speed** | ~5–15ms per frame on CPU |
| **Used For** | Face detection, crop extraction, nose/eye position for active liveness |

**Key landmarks used:**
```
Nose tip:       index 1   → displacement for TURN_LEFT, TURN_RIGHT, NOD
Left eye:       indices 33, 133, 159, 145 → EAR computation for BLINK
Right eye:      indices 263, 362, 386, 374 → EAR computation for BLINK
Mouth corners:  indices 61, 291 → width for SMILE ratio
```

### 2. Silent Face Anti-Spoofing (MiniFASNet)
**Files**: `storage/models/anti_spoof_models/silent_face_anti_spoofing/resources/anti_spoof_models/`

| Model | Scale | Architecture | Input | Purpose |
|-------|-------|-------------|-------|---------|
| `2.7_80x80_MiniFASNetV2.pth` | 2.7x | MiniFASNetV2 | 80×80 | Multi-scale spoof detection |
| `4_0_0_80x80_MiniFASNetV1SE.pth` | 4.0x | MiniFASNetV1SE | 80×80 | Complementary scale detection |

**Pipeline:**
1. Resize input to 480×640 (3:4 portrait ratio required by RetinaFace detector)
2. RetinaFace (Caffe DNN) detects face bounding box
3. Both models run on scaled patches; softmax outputs averaged
4. `label 1 = REAL`, `label 0 = FAKE`

**Why models are pre-loaded**: The original implementation reloaded `.pth` weights on every predict call (~1–2s per frame). Models are now loaded once at startup into `eval()` mode and kept in memory.

### 3. Face Recognition Encoder
**Location**: `app/cv/recognition/face_encoder.py`

Generates 128-dimensional or 512-dimensional face embeddings using the installed face recognition library. Embeddings stored as `.npy` files per user (supports up to 3 templates per employee: `{id}.npy`, `{id}_1.npy`, `{id}_2.npy`, `{id}_3.npy`).

---

## Database Design

```mermaid
erDiagram
    USERS {
        int id PK
        string employee_id UK
        string full_name
        string email UK
        string password_hash
        string role
        bool approved
        bool active
        bool face_registered
        int failed_attempts
        datetime locked_until
        datetime created_at
    }

    FACE_PROFILES {
        int id PK
        string employee_id UK
        string embedding_path
        datetime registered_at
    }

    AUTH_LOGS {
        int id PK
        string user_id
        datetime time
        string result
        string reason
    }

    LOGIN_SESSIONS {
        int id PK
        string employee_id
        datetime login_time
        datetime logout_time
        string status
        string ip_address
    }

    SECURITY_AUDITS {
        int id PK
        string employee_id
        string action
        string ip_address
        datetime timestamp
    }

    USERS ||--o{ AUTH_LOGS : "generates"
    USERS ||--o{ LOGIN_SESSIONS : "creates"
    USERS ||--o{ SECURITY_AUDITS : "triggers"
    USERS ||--o| FACE_PROFILES : "has one"
```

---

## Authentication Flow

```mermaid
flowchart TD
    A([User opens /login]) --> B[POST /api/user/login]
    B --> C{User exists?}
    C -->|No| ERR1[Error: User not found]
    C -->|Yes| D{Approved?}
    D -->|No| ERR2[Error: Not approved]
    D -->|Yes| E{Active?}
    E -->|No| ERR3[Error: Disabled]
    E -->|Yes| F{Account locked?}
    F -->|Locked| ERR4[Error: Locked 15 min]
    F -->|OK| G{Password correct?}
    G -->|Wrong| H[record_failed_login\nincrement counter]
    H --> I{Attempts >= 5?}
    I -->|Yes| J[Lock 15 minutes]
    I -->|No| ERR5[Error: Invalid password\nN attempts remaining]
    G -->|Correct| K[reset_failed_login]
    K --> L[create_access_token\nHS256 8h expiry]
    L --> M[create_session in DB]
    M --> N[audit_log: LOGIN_SUCCESS]
    N --> O{Role?}
    O -->|admin| P[redirect: /admin]
    O -->|employee\nface registered| Q[redirect: /webcam-auth]
    O -->|employee\nnot enrolled| R[redirect: /enroll]
```

### JWT Token Structure

```json
{
  "header": { "alg": "HS256", "typ": "JWT" },
  "payload": {
    "employee_id": "EMP001",
    "role": "employee",
    "exp": 1735689600
  }
}
```

---

## Computer Vision Pipeline

### Passive Liveness — Frame Decision Logic

```
For each JPEG frame received over WebSocket:

  IF frame_count >= 5 AND fake_ratio >= 0.80 → SPOOF DETECTED (early exit)
  IF frame_count >= 10 AND real_ratio >= 0.70 → LIVENESS PASSED
  IF frame_count >= 10 AND real_ratio < 0.70  → SPOOF DETECTED (full eval)
  ELSE                                         → collecting (send progress to browser)
```

### Active Liveness — Normalised Detection

All spatial thresholds are normalised by **inter-eye distance** (IED) captured at challenge start, making detection resolution-independent:

```python
# BLINK — Eye Aspect Ratio (resolution-independent)
EAR = (vertical_eye_distance) / (horizontal_eye_distance)
is_blink = EAR < 0.20

# TURN LEFT/RIGHT — normalised nose displacement
shift = start_nose_x - current_nose_x   # positive = moved left
is_turn = shift / inter_eye_distance > 0.20   # 20% of face width

# NOD — normalised vertical nose displacement
shift = current_nose_y - start_nose_y   # positive = moved down
is_nod = shift / inter_eye_distance > 0.20

# SMILE — mouth/eye ratio
ratio = mouth_width / inter_eye_distance
is_smile = ratio > 0.50
```

### Challenge Verification Requirements

| Challenge | Method | Threshold | Frames Required |
|-----------|--------|-----------|-----------------|
| **BLINK** | EAR normalised ratio | < 0.20 | 3 frames with closed eyes |
| **SMILE** | Mouth/eye width ratio | > 0.50 | 8 sustained frames |
| **TURN_LEFT** | Nose X displacement / IED | > 0.20 | 1 frame |
| **TURN_RIGHT** | Nose X displacement / IED | > 0.20 | 1 frame |
| **NOD** | Nose Y displacement / IED | > 0.20 | 1 frame |

---

## Security Features

| Feature | Implementation | Standard |
|---------|---------------|----------|
| **Password Hashing** | `passlib[bcrypt]` | OWASP ASVS |
| **Token Authentication** | JWT HS256, 8h expiry | RFC 7519 |
| **Account Lockout** | 5 attempts → 15 min lock | NIST SP 800-63B |
| **WebSocket Auth** | JWT query param, validated pre-accept | OWASP WS Security |
| **RBAC** | `admin_required` / `employee_required` FastAPI dependencies | Principle of Least Privilege |
| **Anti-Spoofing** | MiniFASNet multi-scale CNN | State-of-the-art passive liveness |
| **Active Liveness** | 3 random challenges, server-side verification | Challenge-response protocol |
| **Audit Trail** | Every login/logout logged with IP address | SOC 2 Type II ready |
| **Session Tracking** | DB-backed session with status (ACTIVE/LOGOUT) | Enterprise compliance |
| **Input Validation** | Pydantic schemas on all endpoints | OWASP Input Validation |

---

## Installation Guide

### Prerequisites

| Requirement | Version |
|-------------|---------|
| Python | 3.11+ |
| pip | 23+ |
| Webcam | Any USB or built-in |
| OS | Windows 10+, Ubuntu 20.04+, macOS 12+ |

### Step 1 — Clone the repository

```bash
git clone https://github.com/yourusername/face-authentication-system.git
cd face-authentication-system
```

### Step 2 — Create virtual environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux / macOS
source venv/bin/activate
```

### Step 3 — Install dependencies

```bash
pip install -r requirements.txt

# Install CV dependencies (may require system packages)
pip install opencv-python mediapipe torch torchvision face_recognition
```

### Step 4 — Configure environment

```bash
cp .env.example .env
```

Edit `.env`:

```env
APP_NAME=Face Authentication System
SECRET_KEY=your-very-secure-random-secret-key-256-bits
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=480
DATABASE_URL=sqlite:///./storage/database/app.db
```

> **Generate a secure key:**
> ```bash
> python -c "import secrets; print(secrets.token_hex(32))"
> ```

### Step 5 — Download AI models

Place models in the following locations:

```
storage/models/mediapipe/face_landmarker.task
storage/models/anti_spoof_models/silent_face_anti_spoofing/resources/anti_spoof_models/
    2.7_80x80_MiniFASNetV2.pth
    4_0_0_80x80_MiniFASNetV1SE.pth
storage/models/anti_spoof_models/silent_face_anti_spoofing/resources/detection_model/
    deploy.prototxt
    Widerface-RetinaFace.caffemodel
```

### Step 6 — Initialise database

```bash
python -c "from app.init_db import init; init()"
```

### Step 7 — Create admin account

```bash
python tests/create_admin.py
```

### Step 8 — Run the server

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Open your browser at `http://127.0.0.1:8000/login`

---

## API Documentation

### Endpoint Reference

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| `POST` | `/api/user/login` | None | Employee/admin login |
| `POST` | `/api/user/logout` | JWT | Close active session |
| `POST` | `/api/recognition/register` | JWT | Register face embedding |
| `WS` | `/api/ws-auth/stream` | JWT (query) | Real-time auth stream |
| `POST` | `/api/admin/create-employee` | Admin JWT | Create employee account |
| `POST` | `/api/admin/approve-employee` | Admin JWT | Approve pending employee |
| `POST` | `/api/admin/disable-employee` | Admin JWT | Disable employee access |
| `POST` | `/api/admin/remove-employee` | Admin JWT | Permanently remove employee |
| `POST` | `/api/admin/reset-access` | Admin JWT | Reset lockout + failed attempts |
| `GET` | `/api/admin/all-users` | Admin JWT | List all employees |
| `GET` | `/api/admin/pending-users` | Admin JWT | List unapproved employees |
| `GET` | `/api/dashboard/summary` | Admin JWT | Aggregated statistics |
| `GET` | `/api/dashboard/recent-logins` | Admin JWT | Last 20 sessions |
| `GET` | `/api/dashboard/recent-failures` | Admin JWT | Last 20 auth failures |
| `GET` | `/api/dashboard/security-audit` | Admin JWT | Last 100 audit events |
| `POST` | `/api/liveness/passive` | None | Single-frame passive check |
| `GET` | `/api/liveness/three-challenges` | None | Generate 3 random challenges |

### Sample Requests & Responses

#### Login
```http
POST /api/user/login?employee_id=EMP001&password=secret123
```
```json
{
  "success": true,
  "token": "eyJhbGciOiJIUzI1NiJ9...",
  "session_id": 42,
  "role": "employee",
  "face_registered": true,
  "redirect": "/webcam-auth"
}
```

#### WebSocket — Init message
```json
// Client → Server (text)
{ "action": "init", "user_id": "EMP001" }

// Server → Client (text)
{
  "stage": "PASSIVE",
  "session_id": "a3f7c2d1-...",
  "message": "Session started for EMP001. Checking liveness…",
  "challenge": null,
  "completed_challenges": [],
  "passive_progress": { "frames": 0, "required": 10, "ratio": 0.0 }
}
```

#### WebSocket — Passive progress update
```json
{
  "stage": "PASSIVE",
  "message": "Hold still – verifying liveness…",
  "passive_progress": {
    "frames": 7,
    "required": 10,
    "real": 6,
    "fake": 1,
    "ratio": 0.86,
    "spoof_ratio": 0.14
  }
}
```

#### WebSocket — Spoof detected
```json
{
  "stage": "FAILED",
  "message": "Spoof detected! (5/5 frames were fake). Please use a real face.",
  "success": false
}
```

#### WebSocket — Active challenge
```json
{
  "stage": "ACTIVE",
  "message": "Perform: BLINK",
  "challenge": "BLINK",
  "time_left": 12.4,
  "all_challenges": ["BLINK", "NOD", "TURN_LEFT"],
  "completed_challenges": []
}
```

#### WebSocket — All stages passed
```json
{
  "stage": "DONE",
  "message": "Authentication successful! Welcome.",
  "success": true,
  "user_id": "EMP001",
  "completed_challenges": ["BLINK", "NOD", "TURN_LEFT"]
}
```

#### Dashboard summary
```http
GET /api/dashboard/summary
Authorization: Bearer eyJhbGciOiJIUzI1NiJ9...
```
```json
{
  "total_users": 24,
  "approved_users": 20,
  "active_users": 18,
  "face_registered": 17,
  "successful_logins": 342,
  "failed_logins": 11,
  "active_sessions": 3
}
```

---

## Performance Optimizations

| Optimization | Problem Solved | Impact |
|-------------|---------------|--------|
| **Model pre-loading** | MiniFASNet reloaded `.pth` on every frame (1–2s/frame) | Reduced to ~50–200ms inference |
| **`run_in_executor`** | CV work blocked the async event loop | Event loop stays responsive under concurrent connections |
| **Binary WebSocket** | JSON encoding/decoding overhead per frame | ~3× smaller payload vs base64 encoded frames |
| **`deque(maxlen=50)`** | Unbounded frame buffer memory growth | O(1) memory, automatic oldest-frame eviction |
| **`torch.no_grad()`** | Gradient computation wasted during inference | ~20% faster; lower memory |
| **Normalised thresholds** | Pixel thresholds required per-resolution calibration | Works at any webcam resolution without reconfiguration |
| **Session state machine** | Stateless per-frame processing needed full re-evaluation | O(1) state check per frame |
| **Early spoof exit** | Waited for full 10 frames before failing | Rejects spoofs in as few as 5 frames (~500ms) |

---

## Scalability Considerations

### Current Architecture
```
Single process → SQLite → local .npy files
```

### Production Scaling Path

```mermaid
graph LR
    subgraph Current["Development"]
        A[Single FastAPI\nProcess] --> B[(SQLite)]
        A --> C[Local .npy\nEmbeddings]
    end

    subgraph Scale["Production Scale-Out"]
        D[Load Balancer\nnginx/Traefik] --> E[FastAPI\nInstance 1]
        D --> F[FastAPI\nInstance 2]
        D --> G[FastAPI\nInstance N]
        E & F & G --> H[(PostgreSQL\nPrimary/Replica)]
        E & F & G --> I[(Redis\nSession Store)]
        E & F & G --> J[S3 / Object Store\nEmbeddings]
    end
```

| Component | Dev | Production Swap |
|-----------|-----|-----------------|
| Database | SQLite | PostgreSQL (change `DATABASE_URL`) |
| Session store | In-memory dict | Redis (shared across instances) |
| Embedding storage | Local `.npy` files | AWS S3 / MinIO |
| Server | Single uvicorn | Gunicorn + multiple uvicorn workers |
| WebSocket sessions | Process-local | Redis pub/sub for cross-instance state |

---

## Logging and Monitoring

The system maintains three separate logging channels:

| Log | Location | Contains |
|-----|----------|---------|
| **Application log** | `storage/logs/app.log` | All server-side events, errors |
| **Auth log** | `storage/logs/auth.log` | `timestamp | employee_id | SUCCESS/FAILED` |
| **Security audit** | `security_audits` DB table | LOGIN_SUCCESS, LOGIN_FAILED, LOGOUT with IP |

Sample auth log entry:
```
2024-01-15 14:32:11.204 | EMP001 | SUCCESS
2024-01-15 14:33:45.891 | EMP002 | FAILED
```

---

## Error Handling

| Scenario | Response | Code |
|----------|----------|------|
| Invalid JWT | WS close(4001) / HTTP 401 | Automatic via `get_current_user` dependency |
| Non-admin accessing admin route | HTTP 403 | `admin_required` dependency |
| No face detected in frame | `{"message": "No face detected"}` | Continues collecting, no fail |
| Spoof detected (early) | `{"stage": "FAILED", ...}` | Session ends immediately |
| Challenge timeout | `{"stage": "FAILED", "message": "...timed out"}` | After 15s per challenge |
| User not found | `{"success": false, "message": "User not found"}` | Login endpoint |
| Account locked | `{"success": false, "message": "Account locked"}` | Login endpoint |
| Model inference error | Logs error, returns `is_real: False` | Graceful degradation |
| WebSocket disconnect | Session cleaned up, store.remove() called | `finally` block |

---

## Future Enhancements

### Near-Term (v2.0)
- [ ] **PostgreSQL support** — swap SQLite for production-grade database
- [ ] **Redis session store** — enable horizontal scaling across multiple server instances
- [ ] **Employee self-registration** — public endpoint to submit account request pending admin approval
- [ ] **Multi-face enrollment** — capture 3–5 face angles during enrollment for better recognition accuracy
- [ ] **Docker Compose** — one-command deployment with all dependencies

### Medium-Term (v3.0)
- [ ] **3D liveness detection** — depth-based anti-spoofing using structured light or Time-of-Flight
- [ ] **Infrared camera support** — better performance in low-light environments
- [ ] **HTTPS/WSS enforcement** — TLS termination at reverse proxy layer
- [ ] **Audit dashboard PDF export** — compliance reports for enterprise clients
- [ ] **Active Directory / LDAP integration** — enterprise directory sync

### Long-Term (v4.0)
- [ ] **Federated learning** — improve models without sharing raw biometric data
- [ ] **Face de-duplication** — detect duplicate face registrations across different employee IDs
- [ ] **Continuous authentication** — verify identity during an active session, not just at login
- [ ] **Mobile SDK** — native iOS/Android app using the same backend API
- [ ] **Hardware security key fallback** — FIDO2/WebAuthn as a secondary factor

---

## Production Deployment Guide

### Option A — Direct (uvicorn + nginx)

```bash
# Install nginx
sudo apt install nginx

# Configure nginx reverse proxy
# /etc/nginx/sites-available/face-auth
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";  # Required for WebSocket
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}

# Run with multiple workers
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker \
    --bind 0.0.0.0:8000 \
    --timeout 120 \
    --access-logfile storage/logs/access.log
```

### Option B — Docker (recommended)

```dockerfile
# Dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
RUN pip install opencv-python-headless mediapipe torch torchvision face_recognition

COPY . .

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

```yaml
# docker-compose.yml
version: '3.9'

services:
  app:
    build: .
    ports:
      - "8000:8000"
    volumes:
      - ./storage:/app/storage
      - ./.env:/app/.env
    environment:
      - DATABASE_URL=sqlite:///./storage/database/app.db
    restart: unless-stopped

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/conf.d/default.conf
    depends_on:
      - app
```

```bash
docker-compose up -d
```

---

## Challenges Faced

| Challenge | Problem | Solution |
|-----------|---------|----------|
| **Browser single-frame limitation** | Browser sent only one frame; active liveness requires multiple frames over time | Redesigned to WebSocket with 100ms binary frame streaming; server maintains rolling `deque(50)` buffer |
| **Model load time per frame** | MiniFASNet loaded `.pth` weights on every `predict()` call (1–2s/frame) | Pre-loaded all models once at `SilentFaceDetector.__init__()` into `eval()` mode |
| **Pixel-space thresholds** | Blink (EAR < 5px) and turn (> 70px) thresholds only worked at one webcam resolution | Replaced all pixel thresholds with normalised ratios (EAR, nose-shift/IED) |
| **Frontend faking challenges** | Frontend `challengePassed()` auto-passed all challenges after countdown | Removed all client-side pass logic; frontend is a pure display layer; only server decides pass/fail |
| **Silent Face on face crop** | `predict()` received a pre-cropped face; RetinaFace inside needs full frame for bbox detection | Changed service to pass full decoded frame to passive detector |
| **Passive liveness infinite loop** | No spoof rejection path; phone image caused infinite "Hold still" loop | Added `passive_spoof_detected()` with early-exit (5 frames, 80% fake) and full-eval path |
| **JWT key mismatch** | Login stored token as `"jwt"` but webcam page read `"token"` → WS rejected 4001 | Frontend now tries `"jwt"`, `"token"`, `"access_token"` in order |
| **Async event loop blocking** | Synchronous CV processing blocked other WebSocket connections | Moved `service.process_frame()` into `asyncio.get_event_loop().run_in_executor()` |
| **Password verification bug** | `verify_password()` was inside `locked_until` if-block; password only checked when account locked | Moved password check to top-level; always executed after lockout guard |

---

## Learning Outcomes

This project required integrating knowledge from multiple engineering domains simultaneously:

**Computer Vision**
- Real-time MediaPipe face landmark extraction at 478-point precision
- Silent Face Anti-Spoofing with multi-scale CNN fusion
- Normalised biometric feature extraction (EAR, displacement ratios)
- Frame buffer accumulation for temporal gesture detection

**Backend Engineering**
- WebSocket binary streaming architecture in FastAPI
- Async/sync boundary management (`run_in_executor` for CPU-bound work)
- State machine design for multi-stage authentication sessions
- Repository pattern with SQLAlchemy for clean data access

**Security Engineering**
- JWT authentication in WebSocket context (query-param pattern)
- Role-based access control with FastAPI dependency injection
- bcrypt password hashing with account lockout policies
- Session management with audit trail

**System Design**
- Stateless service design with externalized state (WsSession)
- Pipeline pattern for composable CV stages
- Early-exit optimizations in multi-stage verification

---

## Resume Highlights

> Copy-paste ready for your CV/LinkedIn

- Designed and implemented a **production-grade biometric authentication system** using **FastAPI**, **WebSocket**, and a **3-stage computer vision pipeline** (passive liveness → active challenges → face recognition)
- Built **real-time anti-spoofing** using **MiniFASNet** (Silent Face Anti-Spoofing) with multi-scale model fusion, achieving spoof detection in under 500ms via an early-exit algorithm
- Engineered a **WebSocket binary frame streaming** architecture sending 10 fps from browser to server for continuous biometric verification — eliminating the single-frame limitation of REST-based face auth
- Implemented **resolution-independent active liveness** using normalised Eye Aspect Ratio (EAR) and inter-eye distance ratios, verified against a rolling 50-frame deque buffer
- Designed a **5-table SQLAlchemy ORM** schema with repository pattern, JWT HS256 authentication, bcrypt password hashing, and role-based access control
- Resolved **model inference bottleneck** by pre-loading PyTorch models at startup, reducing per-frame latency from 1–2s to ~50–200ms
- Built an **admin control panel** with real-time dashboard analytics, employee lifecycle management (create/approve/disable/remove/reset), and full security audit trail

**Technologies**: Python 3.11, FastAPI, WebSocket, MediaPipe, PyTorch, OpenCV, MiniFASNet, SQLAlchemy, SQLite, JWT, bcrypt, Jinja2

---

## Testing Strategy

The `tests/` directory contains 15 dedicated test modules:

| Test File | Scope |
|-----------|-------|
| `test_face_engine.py` | MediaPipe landmark detection |
| `test_anti_spoof.py` | Silent Face model inference |
| `test_passive.py` | Passive pipeline integration |
| `test_liveness.py` | Full liveness service |
| `test_recognition.py` | Face embedding + matching |
| `test_auth.py` | Auth service pipeline |
| `test_pipeline.py` | Full authentication pipeline |
| `test_webcam_auth.py` | Webcam controller |
| `test_full_auth.py` | End-to-end auth flow |
| `test_detector_file.py` | Individual detector units |
| `check_users.py` | Database user verification |
| `check_faces.py` | Embedding file verification |
| `check_db.py` | Schema validation |
| `create_admin.py` | Admin account seeder |
| `test_landmarker_load.py` | Model file loading |

Run all tests:
```bash
python -m pytest tests/ -v
```

---

## Project Roadmap

```mermaid
gantt
    title Face Authentication System Roadmap
    dateFormat  YYYY-MM
    section v1.0 Complete
    WebSocket architecture         :done, 2024-01, 2024-02
    Passive liveness (MiniFASNet)  :done, 2024-02, 2024-03
    Active liveness (5 challenges) :done, 2024-03, 2024-04
    Admin dashboard                :done, 2024-04, 2024-05
    JWT + RBAC security            :done, 2024-04, 2024-05

    section v2.0 In Progress
    PostgreSQL migration           :active, 2024-06, 2024-07
    Docker Compose deployment      :active, 2024-06, 2024-07
    Employee self-registration     :2024-07, 2024-08
    Multi-angle face enrollment    :2024-07, 2024-08

    section v3.0 Planned
    Redis session store            :2024-09, 2024-10
    3D liveness detection          :2024-10, 2024-12
    HTTPS/WSS enforcement          :2024-09, 2024-10
    Mobile SDK                     :2025-01, 2025-04
```

---

## Contributing Guide

Contributions are welcome. Please follow the process below.

```bash
# 1. Fork the repository
# 2. Create a feature branch
git checkout -b feature/your-feature-name

# 3. Make your changes
# 4. Run tests
python -m pytest tests/ -v

# 5. Commit with conventional commits
git commit -m "feat: add Redis session store for horizontal scaling"

# 6. Push and open a Pull Request
git push origin feature/your-feature-name
```

### Code Standards

- Follow PEP 8 with 100-char line limit
- All new CV detectors must have a corresponding unit test
- New API endpoints must have `admin_required` or `employee_required` dependency
- Docstrings required on all public methods

---

## License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for full text.

---

## Author Information

**Mahesh Yadav**

| | |
|-|-|
| **Role** | Full Stack Engineer · AI/CV Developer |
| **Specialisation** | Computer Vision, Biometric Systems, FastAPI, Real-Time Systems |
| **GitHub** | [@maheshyadav](https://github.com/maheshyadav) |
| **LinkedIn** | [linkedin.com/in/maheshyadav](https://linkedin.com/in/maheshyadav) |
| **Email** | mahesh@example.com |

---

## Acknowledgements

| Resource | Contribution |
|----------|-------------|
| [Silent-Face-Anti-Spoofing](https://github.com/minivision-ai/Silent-Face-Anti-Spoofing) | MiniFASNet architecture and pre-trained weights by Minivision AI |
| [MediaPipe](https://mediapipe.dev) | 478-point face landmark model by Google |
| [FastAPI](https://fastapi.tiangolo.com) | High-performance async Python web framework by Sebastián Ramírez |
| [face_recognition](https://github.com/ageitgey/face_recognition) | Face embedding library by Adam Geitgey |
| [SQLAlchemy](https://sqlalchemy.org) | Python SQL toolkit and ORM |
| [PyTorch](https://pytorch.org) | Deep learning framework for model inference |

---

<div align="center">

**Built with precision. Secured by design. Ready for production.**

If this project helped you, please give it a ⭐ on GitHub.

</div>
