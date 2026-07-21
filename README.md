# Face Authentication & Banking Assistant System

A browser-based, passwordless biometric authentication platform combined with an intelligent banking assistant. The system uses real-time video frame streaming over WebSockets to run server-side passive anti-spoofing and randomized active gesture challenges before verifying user identity. Once authenticated, users gain access to a mock banking portal featuring PDF statement uploads and a retrieval-augmented generation (RAG) transaction chatbot.

## Table of Contents

- [Project Overview](#project-overview)
- [Problem Statement](#problem-statement)
- [Solution](#solution)
- [Key Features](#key-features)
- [Project Architecture](#project-architecture)
- [End-to-End Workflow](#end-to-end-workflow)
- [Folder Structure](#folder-structure)
- [Technology Stack](#technology-stack)
- [Installation](#installation)
- [Environment Variables](#environment-variables)
- [Running the Project](#running-the-project)
- [API Documentation](#api-documentation)
- [Database Design](#database-design)
- [AI/ML Pipeline](#aiml-pipeline)
- [Project Flow Diagram](#project-flow-diagram)
- [Security](#security)
- [Logging](#logging)
- [Error Handling](#error-handling)
- [Testing](#testing)
- [Performance](#performance)
- [Deployment](#deployment)
- [Future Improvements](#future-improvements)
- [Contributing](#contributing)
- [License](#license)
- [Acknowledgements](#acknowledgements)

---

## Project Overview

This repository houses a secure biometric application providing passwordless web access. It uses standard webcams and streams image frames directly to a FastAPI backend over a persistent WebSocket connection. Rather than relying on simple client-side checks, all calculations—including passive liveness, gesture evaluation, and face matching—are managed on the server. Once the system approves the user's liveness and identity, it issues a secure JSON Web Token (JWT) that unlocks personal banking functions. Users can then view transactions, deposit funds, transfer balances, upload bank statement PDFs, and query details using an AI chatbot that reads their statement history. 

To simplify hosting on serverless runtimes like Vercel, the platform includes a mock mode toggle. When active, it bypasses binary heavy dependencies like PyTorch and sentence-transformers, allowing easy demonstration without losing web application usability.

---

## Problem Statement

Traditional authentication approaches rely on passwords that users easily forget, reuse, or leak. While modern biometric options exist, they are often locked to physical devices (such as Apple FaceID or Windows Hello) and are hard to integrate into generic, web-based business portals.

Simple face unlock systems are also highly vulnerable to presentation attacks. An attacker can easily spoof them by showing a printed photograph, running a pre-recorded video on a phone screen, or wearing a printed mask. Furthermore, typical browser-based solutions that verify identity on the client side are vulnerable to tampering, as users can intercept and mock successful responses.

Finally, standard document-level chatbots often suffer from mathematical hallucinations when reading financial data. A typical vector database retrieval pattern might retrieve unrelated sections or cut off key transactions, returning inaccurate calculations for queries like "How much did I spend on groceries last month?".

---

## Solution

We resolve these issues with a server-side biometric pipeline and a hybrid database-driven RAG architecture:

* **Server-Authorized WebSockets**: The client browser functions strictly as a video capture and rendering layer, sending raw JPEG frames every 100ms. All verification logic runs on the backend.
* **Passive Anti-Spoofing**: A multi-scale CNN (MiniFASNet) trained on Silent-Face-Anti-Spoofing databases detects texture, depth, and reflection differences between live faces and 2D media.
* **Randomized Active Challenges**: The server sends a sequence of three random gesture challenges (e.g. BLINK, SMILE, TURN_LEFT, TURN_RIGHT, NOD). The backend evaluates a sliding history of landmarker coordinates to prevent playback loops.
* **Biometric Identity Matching**: Once liveness is verified, the server extracts a 128-dimensional embedding from the live crop and performs cosine matching against the template saved during enrollment.
* **Hybrid RAG Chatbot**: For transaction queries, the chatbot checks database tables directly when total transactions are small (<= 150), ensuring 100% mathematical accuracy. For larger transaction counts, the chatbot seamlessly falls back to a FAISS vector index using BGE-small text embeddings.

---

## Key Features

### 1. Biometric Authentication & Liveness Checking
* **Zero-Password Login**: Authenticate securely using only a web camera.
* **Real-time Streaming**: JPEG frames are streamed over WebSockets every 100ms.
* **Dual-Model Passive Liveness**: Parallel evaluation using scale 2.7x and 4.0x MiniFASNet models to detect printed pictures and digital screen playback.
* **Robust Active Challenges**: Verification of eye blink, smile, head turns, and head nods. Thresholds are normalised against inter-eye distances to support varying camera resolutions and face distances.
* **Instant Verification**: Face template matching using a distance threshold (default 0.6) via dlib-backed face encodings.

### 2. Banking Dashboard & RAG Assistant
* **Personal Portal**: View balances, transactions, and account details.
* **Smart PDF Extraction**: Automatically parses digital PDFs natively using PyPDF. Automatically detects scanned document uploads and runs OCR using EasyOCR to extract text.
* **LLM Statement Parsing**: Calls Groq's Llama-3.1 API with structured JSON responses to parse raw statement text into standard database transaction schemas.
* **Deterministic RAG Routing**: Bypasses vector lookups when reading small statements (<= 150 transactions), compiling the complete transaction database ledger into the prompt for absolute mathematical accuracy.
* **Semantic Retrieval Fallback**: Queries a local FAISS index with BGE-small-en-v1.5 embeddings for large statements, retrieving the top 8 matches.

### 3. Portal Control & Admin Operations
* **Account Request Flow**: Users submit detailed KYC profiles and initial face enrollment. Admins review pending profiles, generate official bank account numbers/customer IDs, and approve users.
* **Account Lockouts**: If a user tries conventional password fallback login, 5 failed attempts trigger a 15-minute lockout. Admins can manually unlock accounts.
* **Security Logs**: Session logs and audit trails track logins, logouts, actions, and client IP addresses.

---

## Project Architecture

```
                                      +---------------------------------------------+
                                      |                Web Browser                  |
                                      |  (Webcam frame capture & Canvas rendering)  |
                                      +-------+-----------------------------^-------+
                                              |                             |
                                      JPEG frames (100ms)               State updates
                                              |                             |
                                      +-------v-----------------------------+-------+
                                      |             FastAPI Server                  |
                                      |          (WS Stream Endpoint)               |
                                      +-------+-----------------------------^-------+
                                              |                             |
                                       Extract Frames                  Return JWT Token
                                              |                             |
                                      +-------v-----------------------------+-------+
                                      |         Active Session Manager              |
                                      |           (WsSession Manager)               |
                                      +-------+-----------------------------^-------+
                                              |                             |
                                              |       [Phase 1]             |
                                              +----> Passive Liveness       |
                                              |      (MiniFASNet V1/V2)     |
                                              |                             |
                                              |       [Phase 2]             |
                                              +----> Active Challenges      |
                                              |      (Blink, Nod, Smile)    |
                                              |                             |
                                              |       [Phase 3]             |
                                              +----> Face Verification      |
                                                     (dlib 128D Cosine)     |
                                                                            |
                                                                  If authenticated successfully
                                                                            |
                                                                    +-------v-------+
                                                                    | Banking Portal|
                                                                    +-------+-------+
                                                                            |
                              +--------------------+------------------------+-----------------------+
                              |                    |                                                |
                      PDF Statement Upload   RAG Chatbot Queries                              Admin Controls
                              |                    |                                                |
                      +-------v-------+    +-------v--------------------+                   +-------v-------+
                      | PyPDF/EasyOCR |    | Hybrid Routing             |                   | Admin Services|
                      +-------+-------+    | (Ledger Context Generator) |                   +-------+-------+
                              |            +-------+------------+-------+                           |
                      +-------v-------+            |            |                                   |
                      | Groq Parser   |      If <= 150 txs   If > 150 txs                    +------v-------+
                      +-------+-------+            |            |                            | CRUD, Reset  |
                              |            +-------v-------+  +-v-------------+              | Lockouts     |
                      +-------v-------+    | SQL DB Query  |  | FAISS Index   |              +------+-------+
                      | Database Save |    +-------+-------+  +-------+-------+                     |
                      +---------------+            |                  |                             |
                                                   +--------+---------+                             |
                                                            |                                       |
                                                    +-------v-------+                               |
                                                    | Groq Llama QA |                               |
                                                    +-------+-------+                               |
                                                            |                                       |
                                                    +-------v---------------------------------------v-------+
                                                    |                     SQLite Database                   |
                                                    |     (Users, App Records, Logs, Statements, TXs)      |
                                                    +-------------------------------------------------------+
```

1. **Frontend**: The browser requests permissions to the user webcam. It captures frames every 100ms and draws them onto a canvas. The canvas is converted to binary JPEG bytes and streamed over a secure WebSocket connection `/api/ws-auth/stream?token=<JWT>`.
2. **API Layer**: FastAPI routes incoming WebSocket traffic to `ws_auth.py`. If the JWT token inside the query parameters is invalid or expired, the connection is instantly rejected with code 4001. 
3. **Business Logic**: WsSession maintains the current authentication phase for each socket connection. The frames are dispatched using `asyncio.get_event_loop().run_in_executor()` to run CPU-bound computer vision models in a separate thread pool.
4. **Services**:
   * `FaceAnalysisEngine` extracts facial landmarks from each frame using a MediaPipe task model.
   * `SilentFaceDetector` performs texture analysis to verify passive liveness.
   * `FrameActiveVerifier` processes a rolling history of landmarks to confirm blinks, head turns, smiles, or nods.
   * `RecognitionPipeline` compares the live face encoding to the user's stored database embedding.
5. **Database**: SQLAlchemy provides transaction wrappers to an SQLite instance. It stores application records, approved user profiles, transactions, and audit logs.
6. **External APIs**: Groq's API is used to parse raw bank statements into structured JSON objects and to generate RAG responses from banking context.
7. **Storage**: The filesystem acts as local storage for uploaded statement PDFs (`storage/statements/`), face images (`storage/faces/`), and FAISS search indices (`storage/vectors/faiss/`).
8. **Response**: If all stages pass, the socket sends a `DONE` stage update containing a redirect path. The browser redirects the user to the banking dashboard.

---

## End-to-End Workflow

1. **User Enrollment**
   * The user opens the `/register` page and enters their personal profile details (KYC details: date of birth, phone, address, government ID).
   * The registration page initializes the webcam, captures a clean snapshot, and calls `POST /api/user/register`.
   * The backend validates that the email and application are unique. It processes the face image to ensure a face is detected and computes a 128D embedding.
   * The backend saves the profile details and face embedding in the `applications` table, setting the status to `pending`. The raw image is saved to `storage/faces/pending_{id}.jpg`.

2. **Admin Review**
   * The administrator logs into the `/admin` portal (protected by JWT authentication and an `admin_required` check).
   * The admin queries `GET /api/admin/pending-applications` to view the list of pending applications.
   * The admin reviews the profile and clicks "Approve", supplying a generated `customer_id` and a unique `account_number`.
   * The backend transitions the application status to `approved`, creates a corresponding entry in the `users` table, copies the face embedding, and saves the user.

3. **Authentication Handshake**
   * The user visits the `/login` page and types their Employee ID. The page queries `GET /api/user/dashboard-access` to verify that their account is approved, active, and contains a registered face.
   * If valid, the client opens a WebSocket connection to `ws://host/api/ws-auth/stream?token=<temp_jwt>`.

4. **Passive Liveness Check (Silent Anti-Spoofing)**
   * The browser starts sending binary JPEG frames to the backend. The backend transitions the session stage to `PASSIVE`.
   * The backend runs the frame through `SilentFaceDetector`. It uses RetinaFace to identify the face bounding box and crops multi-scale patches (2.7x and 4.0x).
   * These patches are processed by MiniFASNet models to compute real vs. spoof probabilities.
   * *Spoof check*: If at least 5 frames are analyzed and 80% or more are classified as fake, the session fails immediately.
   * *Success check*: Once 10 frames are collected with at least 70% classified as real, the session moves to the `ACTIVE` stage.

5. **Active Liveness Check (Gesture Challenges)**
   * The server selects 3 random gesture challenges (e.g. `BLINK`, `SMILE`, `TURN_RIGHT`) and sends the first challenge to the client.
   * The browser displays the challenge to the user.
   * As the user performs the action, the backend analyzes landmarker history in the rolling frame buffer:
     * `BLINK`: Looks for 3 frames where the Eye Aspect Ratio (EAR) falls below the closed-eye threshold.
     * `SMILE`: Monitors the mouth-width to eye-distance ratio to verify a smile.
     * `TURN_LEFT`/`TURN_RIGHT`/`NOD`: Checks if the nose coordinates shift by more than 20% of the inter-eye distance relative to the initial nose coordinates.
   * The user must complete each challenge within 15 seconds. If a timeout occurs, the stage shifts to `FAILED`. Once all 3 challenges pass, the session moves to the `RECOGNITION` stage.

6. **Identity Matching**
   * The backend takes the final frame and extracts a 128-dimensional face embedding using `face_recognition` (dlib).
   * It loads the approved user's embedding from the database and calculates the cosine distance between the two vectors.
   * If the distance is less than 0.6, the match is successful. The backend changes the session state to `DONE` and sends the dashboard URL.

7. **Dashboard Interaction**
   * The browser client intercepts the `DONE` state and redirects the user to `/dashboard`.
   * The dashboard queries `/api/user/profile` and displays banking options, transaction lists, and balances.

8. **RAG Pipeline Execution**
   * The user uploads a bank statement PDF. The system processes the file to extract text (using native parsing first, falling back to OCR if scanned).
   * The raw text is sent to Groq's Llama model to format the statement details into a structured JSON structure, which is then parsed and saved to the database.
   * The transaction rows are saved to the database. The text is split into chunks, embedded using BGE-small, and indexed in a FAISS vector database.
   * When the user asks a question via `/api/bank/chat`, the backend retrieves relevant statement data (using the database ledger if transactions <= 150, or FAISS if > 150).
   * The context is combined with the user's question and processed by the Groq LLM to return an accurate response.

---

## Folder Structure

```
face_auth_system/
├── api/                       # Vercel serverless entry points
│   └── index.py               # Main entry wrapper for Vercel imports
├── app/                       # Core application codebase
│   ├── api/                   # FastAPI endpoint routes
│   │   ├── routes/            # Module-specific routers
│   │   │   ├── admin.py       # Admin controls (approvals, lockouts)
│   │   │   ├── auth.py        # Authentication endpoint helpers
│   │   │   ├── banking.py     # Statement uploads and RAG chatbot API
│   │   │   ├── user.py        # Registration, login, profile routes
│   │   │   ├── ws_auth.py     # WebSocket binary streaming endpoint
│   │   │   └── ...            # Other auxiliary routers
│   │   └── dependencies.py    # Common API dependencies (database, current user)
│   ├── core/                  # System core modules
│   │   ├── auth.py            # JWT token helpers and user extractors
│   │   ├── config.py          # Pydantic base settings, handles .env variables
│   │   ├── database.py        # SQLAlchemy engine and session builders
│   │   ├── logger.py          # System file logger configurations
│   │   ├── schema.py          # Database schema migrations and SQLite syncs
│   │   └── security.py        # Password hashing mechanisms
│   ├── cv/                    # Computer Vision pipeline components
│   │   ├── active/            # Gesture challenge logic (blink, smile, turn)
│   │   │   ├── blink_detector.py
│   │   │   ├── frame_active_verifier.py
│   │   │   └── ws_session_store.py
│   │   ├── engine/            # Base landmarks and cropping scripts
│   │   │   ├── face_analysis_engine.py  # MediaPipe wrapper
│   │   │   └── face_data.py   # Dataclass holding frame details
│   │   ├── passive/           # Anti-spoofing logic
│   │   │   ├── silent_face_detector.py  # MiniFASNet inference execution
│   │   │   └── ...
│   │   └── recognition/       # Face template matching
│   │       ├── face_encoder.py
│   │       └── matcher.py
│   ├── models/                # SQLAlchemy database models
│   │   ├── application.py     # Pending registration records
│   │   ├── bank_statement.py  # Parsed statement metadata
│   │   ├── transaction.py     # Individual transaction lines
│   │   ├── user.py            # Approved user accounts
│   │   └── ...
│   ├── repositories/          # Database query classes
│   │   ├── bank_repository.py
│   │   ├── user_repository.py
│   │   └── ...
│   ├── services/              # Business logic layers
│   │   ├── banking_service.py # Direct statement processing pipeline
│   │   ├── chatbot_service.py # Hybrid context builder and chatbot logic
│   │   ├── pdf_service.py     # Hybrid PDF text extractor (Native / OCR)
│   │   ├── ws_auth_service.py # WebSocket frame analysis dispatcher
│   │   └── ...
│   ├── static/                # Static assets (scripts, styles, branding)
│   ├── templates/             # HTML Jinja template pages
│   └── utils/                 # General utility scripts
├── storage/                   # Local storage directory (ignored by git)
│   ├── database/              # SQLite database file
│   ├── logs/                  # System log files
│   ├── models/                # Model files (MediaPipe landmarker, MiniFASNet weights)
│   └── statements/            # User uploaded statement PDFs
├── tests/                     # Test suite directory
│   ├── create_admin.py        # Admin account bootstrap utility
│   ├── test_pipeline.py       # Sequential stage check tests
│   └── ...
├── requirements.txt           # Main project dependencies
├── requirements-ml.txt        # Deep learning packages for local ML support
└── vercel.json                # Vercel deployment mappings
```

---

## Technology Stack

* **Frontend**: HTML5, Vanilla CSS (custom styled UI components), JavaScript (WebSocket client, camera stream handler, canvas renderer).
* **Backend**: Python 3.11, FastAPI (asynchronous routes, WebSockets), Uvicorn (ASGI server).
* **Database**: SQLite (local development database), SQLAlchemy (ORM mapper), Python pickle (FAISS metadata persistence).
* **AI/ML**:
  * **MediaPipe**: Real-time facial landmark detection (loading `face_landmarker.task` model).
  * **Silent Face Anti-Spoofing**: PyTorch models (MiniFASNetV1/V2) used to classify presentation attacks.
  * **Face Recognition**: dlib and Python `face_recognition` library to extract 128-dimensional encodings.
  * **EasyOCR & pdf2image**: Scanned PDF text extraction.
  * **Sentence Transformers**: `BAAI/bge-small-en-v1.5` model for text embeddings.
  * **FAISS**: Similarity index library for semantic text retrieval.
  * **LLM Engine**: Groq API (running `llama-3.1-8b-instant`).
* **Authentication**: JWT tokens (signed using HS256), passlib & bcrypt (password hashing).
* **DevOps & Hosting**: Vercel (serverless routing configurations), Python venv (package isolation).

---

## Installation

### Prerequisites
* Python 3.11 installed.
* CMake and Visual Studio C++ build tools (required to compile the `dlib` library).
* Poppler installed and added to the system PATH (required by `pdf2image` to convert PDF pages to images).

### Step 1: Clone the Repository
```bash
git clone https://github.com/Yadavmahesh01/face-authentication-with-liveness-detection.git
cd face-authentication-with-liveness-detection
```

### Step 2: Create a Virtual Environment
```bash
python -m venv venv
venv\Scripts\activate
```

### Step 3: Install Base Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Install Machine Learning Dependencies
Install additional packages required for local machine learning model execution and OCR processing:
```bash
pip install -r requirements-ml.txt
```

### Step 5: Download Model Weights
Before running the project, place the required model weights into the correct directories:
1. Download `face_landmarker.task` from Google MediaPipe models and place it in:
   `storage/models/mediapipe/`
2. Download Silent Face Anti-Spoofing model weights (such as `.pth` checkpoints) and place them in:
   `storage/models/anti_spoof_models/silent_face_anti_spoofing/resources/anti_spoof_models/`

### Step 6: Create the Database
Initialize the database tables and schema:
```bash
python create_db.py
```

### Step 7: Create the Admin Account
Run the admin bootstrap utility to set up default credentials:
```bash
python -m tests.create_admin
```

---

## Environment Variables

Create a file named `.env` in the root directory:

| Variable Name | Purpose | Example / Default Value |
|---|---|---|
| `SECRET_KEY` | Signature key used to encrypt and validate JWT tokens | *Generate a strong random string* |
| `ALGORITHM` | Algorithm used for JWT token validation | `HS256` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Expiration time limit for active user sessions | `480` (8 hours) |
| `DATABASE_URL` | SQLAlchemy connection string | `sqlite:///./storage/database/app.db` |
| `GROQ_API_KEY` | API key used for Llama parsing and chatbot functions | *Your Groq API key* |
| `GROQ_MODEL` | Llama model used for parsing and conversational prompts | `llama-3.1-8b-instant` |
| `LOG_PATH` | File path where security events and audits are logged | `storage/logs/auth.log` |
| `FACES_DIR` | Directory for storing uploaded biometric face images | `storage/faces` |
| `STATEMENTS_DIR` | Directory where uploaded PDF statements are stored | `storage/statements/original_pdf` |
| `TEMP_DIR` | Temporary workspace folder used during PDF OCR processing | `storage/temp` |
| `VECTOR_STORE_DIR` | Directory where FAISS indices are stored | `storage/vectors/faiss` |
| `EMBEDDINGS_DIR` | Directory containing stored face templates | `storage/embeddings/faces` |
| `MAX_UPLOAD_MB` | Maximum file size allowed for PDF uploads | `10` |

---

## Running the Project

### Start the Application
Start the FastAPI server using Uvicorn:
```bash
uvicorn app.main:app --reload
```
* **Uvicorn**: Starts the ASGI server, loading the main application. The `--reload` flag automatically reloads the server when files change.

### Run Local Webcam Testing Utility
Test passive liveness detection locally via your webcam (without running the full web app):
```bash
python test_passive_updated.py
```
* **Webcam Test Utility**: Opens your camera, isolates your face using the landmarker, and runs the passive anti-spoofing models. It prints live confidence scores and labels ("REAL" or "FAKE") directly onto the video display window. Press `ESC` to exit the test.

---

## API Documentation

### 1. User Registration
* **Method**: `POST`
* **Endpoint**: `/api/user/register`
* **Purpose**: Submits a user account application with KYC details and a face template.
* **Request (Form Data)**:
  * `full_name`: John Doe
  * `email`: john@company.com
  * `password`: SecurePassword
  * `date_of_birth`: 1990-01-01
  * `phone_number`: +1234567890
  * `address`: 123 Main St
  * `government_id`: ID-998877
  * `initial_deposit`: 50000 *(in cents)*
  * `face_image`: *Webcam image file upload*
* **Response**:
  ```json
  {
    "success": true,
    "message": "Application submitted successfully. Await admin approval."
  }
  ```

### 2. User Credentials Login
* **Method**: `POST`
* **Endpoint**: `/api/user/login`
* **Purpose**: Authenticates a user ID and password.
* **Request**:
  * `employee_id`: APP-123456
  * `password`: SecurePassword
* **Response**:
  ```json
  {
    "success": true,
    "access_token": "eyJhbGciOi...",
    "token_type": "bearer",
    "role": "employee"
  }
  ```

### 3. Check Dashboard Access
* **Method**: `GET`
* **Endpoint**: `/api/user/dashboard-access`
* **Purpose**: Verifies that a user's account is approved, active, and contains a registered face.
* **Headers**: `Authorization: Bearer <JWT_TOKEN>`
* **Response**:
  ```json
  {
    "success": true,
    "user_id": "APP-123456",
    "full_name": "John Doe",
    "role": "employee",
    "approved": true,
    "active": true,
    "face_registered": true,
    "can_access_dashboard": true,
    "message": "Dashboard access granted"
  }
  ```

### 4. PDF Statement Upload
* **Method**: `POST`
* **Endpoint**: `/api/bank/upload`
* **Purpose**: Uploads a bank statement PDF, extracts transactions, and updates the RAG database.
* **Headers**: `Authorization: Bearer <JWT_TOKEN>`
* **Request (Multipart Form)**:
  * `pdf`: *PDF file*
* **Response**:
  ```json
  {
    "success": true,
    "pdf_path": "storage/statements/original_pdf/APP-123456/...",
    "statement": {
      "bank_name": "Apex Bank",
      "account_holder": "John Doe",
      "account_number": "123-456-789",
      "statement_period": "January 2026",
      "opening_balance": 12000.50,
      "closing_balance": 15400.20,
      "transactions": [
        {
          "date": "2026-01-05",
          "description": "Salary Credit",
          "debit": 0,
          "credit": 5000.00,
          "balance": 17000.50
        }
      ]
    }
  }
  ```

### 5. Chatbot Query
* **Method**: `POST`
* **Endpoint**: `/api/bank/chat`
* **Purpose**: Asks questions about your uploaded statements using context-grounded AI.
* **Headers**: `Authorization: Bearer <JWT_TOKEN>`
* **Request**:
  ```json
  {
    "question": "How much was my closing balance on my Apex Bank statement?"
  }
  ```
* **Response**:
  ```json
  {
    "success": true,
    "answer": "Your closing balance on the Apex Bank statement for January 2026 was ₹15,400.20.",
    "sources": [
      {
        "statement_id": 4,
        "chunk_index": 0,
        "chunk": "Verified structured transaction ledger for Apex Bank (January 2026) loaded from database.",
        "similarity_score": 1.0
      }
    ]
  }
  ```

---

## Database Design

The database uses SQLite via SQLAlchemy. The schema includes the following tables:

### 1. `users`
Stores approved user accounts.
* `id` (INTEGER, Primary Key)
* `employee_id` (VARCHAR, Unique Index)
* `full_name` (VARCHAR)
* `email` (VARCHAR, Unique)
* `password_hash` (VARCHAR)
* `role` (VARCHAR, default="employee")
* `approved` (BOOLEAN, default=False)
* `active` (BOOLEAN, default=False)
* `face_registered` (BOOLEAN, default=False)
* `image_path` (VARCHAR, Nullable)
* `face_embedding` (BLOB/LargeBinary, Nullable) — Holds serialized 128D numpy arrays.
* `failed_attempts` (INTEGER, default=0)
* `locked_until` (DATETIME, Nullable)
* `account_number` (VARCHAR, Unique, Nullable) — Bank account details.
* `customer_id` (VARCHAR, Unique, Nullable)
* `account_type` (VARCHAR, default="checking")
* `date_of_birth` (DATETIME, Nullable) — KYC details.
* `phone_number` (VARCHAR, Nullable)
* `address` (VARCHAR, Nullable)
* `government_id` (VARCHAR, Nullable)
* `initial_deposit` (INTEGER, default=0)
* `created_at` (DATETIME)

### 2. `applications`
Stores pending user registration requests.
* `id` (INTEGER, Primary Key)
* `employee_id` (VARCHAR, Unique Index)
* `full_name` (VARCHAR)
* `email` (VARCHAR, Unique)
* `password_hash` (VARCHAR)
* `initial_deposit` (INTEGER)
* `date_of_birth` (DATETIME, Nullable)
* `phone_number` (VARCHAR, Nullable)
* `address` (VARCHAR, Nullable)
* `government_id` (VARCHAR, Nullable)
* `face_embedding` (BLOB/LargeBinary, Nullable) — Captures the face template during sign up.
* `status` (VARCHAR, default="pending") — `pending`, `approved`, or `rejected`.
* `created_at` (DATETIME)
* `approved_at` (DATETIME, Nullable)

### 3. `bank_statements`
Stores metadata for parsed bank statements.
* `id` (INTEGER, Primary Key)
* `user_id` (VARCHAR, Foreign Key to `users.employee_id`)
* `bank_name` (VARCHAR)
* `account_holder` (VARCHAR)
* `account_number` (VARCHAR)
* `statement_period` (VARCHAR)
* `opening_balance` (FLOAT)
* `closing_balance` (FLOAT)
* `pdf_path` (VARCHAR)
* `created_at` (DATETIME)

### 4. `transactions`
Stores individual transaction entries.
* `id` (INTEGER, Primary Key)
* `statement_id` (INTEGER, Foreign Key to `bank_statements.id`)
* `transaction_date` (VARCHAR)
* `description` (VARCHAR)
* `debit` (FLOAT)
* `credit` (FLOAT)
* `balance` (FLOAT)
* `category` (VARCHAR, default="Unknown")

### 5. `login_sessions`
Tracks active sessions and logout events.
* `id` (INTEGER, Primary Key)
* `employee_id` (VARCHAR)
* `login_time` (DATETIME)
* `logout_time` (DATETIME, Nullable)
* `status` (VARCHAR) — `ACTIVE` or `CLOSED`.
* `ip_address` (VARCHAR, Nullable)

### 6. `auth_logs`
Logs login attempts and authentication outcomes.
* `id` (INTEGER, Primary Key)
* `user_id` (VARCHAR)
* `time` (DATETIME)
* `result` (VARCHAR) — `SUCCESS` or `FAILED`.
* `reason` (VARCHAR, Nullable)

### 7. `security_audits`
Logs key security events.
* `id` (INTEGER, Primary Key)
* `employee_id` (VARCHAR)
* `action` (VARCHAR) — `LOGIN_ATTEMPT`, `LOGOUT`, etc.
* `ip_address` (VARCHAR)
* `timestamp` (DATETIME)

---

## AI/ML Pipeline

```
                                  [Raw Webcam Video Stream]
                                              |
                                              | (JPEG Binary File)
                                              v
                                   [MediaPipe Landmarker]
                                              |
                                 +------------+------------+
                                 |                         |
                                 | (If Passive Stage)      | (If Active Stage)
                                 v                         v
                       [SilentFaceDetector]       [Sliding Frame Buffer]
                                 |                         |
                     (Cropped Scales: 2.7x, 4x)            | (EAR, nose shift, mouth width)
                                 v                         v
                       [MiniFASNet V1/V2]         [Challenge Verification]
                                 |                         |
                   (Requires >=70% real frames)   (Requires 3 correct gestures)
                                 \                         /
                                  \                       /
                                   v                     v
                                  [Face Encoding Extraction]
                                              |
                                              | (dlib 128-dimensional float vector)
                                              v
                                      [Face Verification]
                                              |
                                              | (Cosine matching threshold < 0.6)
                                              v
                                   [Authentication Successful]
```

### 1. Face Landmark Extraction
* **Model**: MediaPipe Face Landmarker model (`face_landmarker.task`).
* **Inference**: MediaPipe tracks facial landmark points in real time. We extract the bounding box coordinates, left eye coordinates (index 33), right eye coordinates (index 263), and nose coordinates (index 1).

### 2. Passive Liveness Verification (Silent Anti-Spoofing)
* **Image Preprocessing**: Raw image frames are converted to a 3:4 aspect ratio (480x640) to standardise model input.
* **Scale Extraction**: The system crops two patches around the face using scales of 2.7x and 4.0x, allowing the model to analyze both fine skin textures and larger context features.
* **MiniFASNet Fusion**: MiniFASNet models process these crops to calculate liveness probabilities. The scores from both models are averaged for a more accurate final prediction.

### 3. Active Liveness Checks (Gesture Detection)
* **Blink Detection**: Evaluates the Eye Aspect Ratio (EAR). If the EAR drops below the closed-eye threshold for 3 consecutive frames, a blink is recorded.
* **Smile Detection**: Tracks the ratio of mouth-width to inter-eye distance. A smile is recorded if this ratio exceeds the threshold for 8 frames.
* **Head Movements (Turns & Nods)**: Tracks nose displacement relative to the initial nose position. A turn or nod is recorded if the nose shifts by more than 20% of the inter-eye distance.

### 4. Biometric Face Recognition
* **Encoding**: Uses the `face_recognition` library to extract a 128-dimensional embedding from the face crop.
* **Verification**: Computes the Euclidean distance between the live embedding and the user's registered template. Matches are accepted if the distance is below the 0.6 threshold.

### 5. Document Processing & Banking RAG
* **Text Extraction**: PyPDF extracts text from uploaded statements. If PyPDF extracts fewer than 300 characters, the file is treated as a scanned document, and EasyOCR runs to extract the text.
* **Structured Parsing**: The extracted text is sent to Groq's Llama model to format the data into a clean JSON structure, which is then parsed and saved to the database.
* **Semantic Vector Storage**: For large statements (> 150 transactions), text is split into chunks, embedded using `BAAI/bge-small-en-v1.5`, and indexed in a FAISS database.
* **Hybrid Prompt Retrieval**:
  * **Digital Ledger**: For statements with <= 150 transactions, the chatbot queries the database directly to build a transaction table context, avoiding vector search limitations and ensuring mathematically accurate answers.
  * **Vector Search Fallback**: For larger datasets, the system falls back to a FAISS semantic search, retrieving the top 8 chunks to build the prompt context.
* **LLM Grounding**: The system sets a low temperature (0.1) on Groq API calls to reduce hallucination and restrict responses to the provided statement context.

---

## Project Flow Diagram

```mermaid
sequence diagram
    autonumber
    actor User as Client Browser
    participant API as FastAPI Router
    participant WS as WebSocket Stream
    participant State as WsSession State
    participant CV as CV Pipeline (MediaPipe/MiniFAS)
    participant DB as SQLite Database

    User->>API: Submit KYC Details & Face Photo (/api/user/register)
    API->>DB: Save application record as "pending"
    Note over API, DB: Admin reviews application via dashboard and approves it
    User->>API: Query account status (/api/user/dashboard-access)
    API-->>User: Returns approved status

    User->>WS: Open WS Stream Connection (/api/liveness/stream?token=JWT)
    WS->>API: Verify token signature
    API-->>WS: Token verified
    WS-->>User: Initial handshake successful (INIT stage)

    loop Every 100ms
        User->>WS: Send binary JPEG frame
        WS->>CV: Process frame (Passive Liveness)
        CV-->>WS: Return probability (real/fake)
        WS->>State: Record frame history
        WS-->>User: Send passive liveness progress updates
    end

    Note over WS, State: Passive liveness check complete (>= 10 frames, >= 70% real)
    WS->>State: Change stage to ACTIVE
    WS-->>User: Request active gesture challenge (e.g. BLINK)

    loop Frame Evaluation
        User->>WS: Send binary JPEG frame
        WS->>State: Add frame landmarker history to sliding buffer
        WS->>CV: Check gesture requirements
        CV-->>WS: Return gesture status (pass/fail)
        alt Gesture complete
            WS->>State: Move to next challenge
            WS-->>User: Request next challenge (e.g. SMILE)
        else Time limit exceeded (15s)
            WS->>State: Change stage to FAILED
            WS-->>User: Authentication failed (Close connection)
        end
    end

    Note over WS, State: All 3 active liveness challenges successfully passed
    WS->>State: Change stage to RECOGNITION
    User->>WS: Send final verification frame
    WS->>DB: Load registered user face embedding
    WS->>CV: Calculate matching distance
    CV-->>WS: Match successful (distance < 0.6)
    WS->>State: Change stage to DONE
    WS-->>User: Authentication successful (Send redirect URL)
    User->>User: Redirect to dashboard
```

---

## Security

* **JWT Tokens**: Secure HS256 tokens are issued upon successful authentication. Tokens expire after 8 hours (`ACCESS_TOKEN_EXPIRE_MINUTES = 480`). WebSocket routes validate tokens during connection handshakes before data transfer begins.
* **Password Hashing**: Conventional password fallbacks are hashed using bcrypt with salt to prevent dictionary attacks.
* **Brute-Force Protection**: 5 failed login attempts lock the account for 15 minutes (`locked_until`). Lockouts apply to password authentication and are logged for admin review.
* **Admin Guard Middleware**: Sensitive operations (approving accounts, resetting lockouts, retrieving audit logs) are protected by dependency injection (`admin_required`), verifying roles before returning data.
* **Input Validation**: Uploaded PDF statements are limited to 10MB (`MAX_UPLOAD_MB`). File MIME types are validated, and incomplete frames are dropped.

---

## Logging

* **Strategy**: Standardised file logging writes system actions, warnings, and errors to `storage/logs/auth.log` (resolved as an absolute path from the project root).
* **Format**:
  `%(asctime)s - %(name)s - %(levelname)s - %(message)s`
* **Coverage**: Tracks key events, including user registrations, admin approvals, liveness check failures, database migrations, and token generation errors.

---

## Error Handling

* **Framework Exception Mapping**: Custom exceptions map standard error cases (e.g., duplicate entries, missing files) to FastAPI HTTP exceptions.
* **WebSocket Error Handling**: WebSocket disconnection errors (`WebSocketDisconnect`) are captured, cleaning up sliding frame buffers and session resources automatically.
* **MediaPipe Fallbacks**: If no face is detected in a frame, the CV pipeline skips analysis, logging "No face detected" and prompting the user to look at the camera rather than crashing.
* **Vercel Mock Environment**: Bypasses heavy deep learning models and binary libraries on Vercel by running mock classes, preventing runtime failures in serverless environments.
* **OCR Fallbacks**: If PyPDF fails to extract text from a scanned PDF document, the system catches the error and runs EasyOCR on parsed page images to extract text.

---

## Testing

The codebase includes a comprehensive test suite of 26 files located in the `tests` directory.

### Run tests
Run the integration test suite to verify pipeline stage changes and user interactions:
```bash
python -m unittest tests/test_pipeline.py
python -m unittest tests/test_full_auth.py
```

### Key Test Files Description
* `test_pipeline.py`: Validates sequence transitions between passive liveness, active challenges, and identity matching.
* `test_full_auth.py`: Runs end-to-end integration tests on login, registration, and session logging routes.
* `test_face_engine.py`: Verifies MediaPipe face landmarker initialization and landmark extraction.
* `test_chatbot.py`: Tests structured RAG chatbot retrieval, statement parsing, and response generation.
* `create_admin.py`: Bootstraps the database with a default administrator user.

---

## Performance

* **Lazy Loading Pattern**: Machine learning models and services (MediaPipe, PyTorch MiniFASNet weights, dlib matches, EasyOCR readers) are loaded only when requested. This saves memory and speeds up server startup times.
* **Multiprocess Offloading**: Uses `asyncio.get_event_loop().run_in_executor()` to run CPU-bound computer vision tasks in a separate thread pool, keeping the main event loop responsive.
* **Hybrid Prompt Routing**: Avoids vector database search latencies for small bank statements (<= 150 transactions) by querying the SQLite database directly, returning faster, mathematically accurate responses.
* **Optimized FAISS Indices**: Uses index-flat IP metric indices for fast cosine searches on text chunks.

---

## Deployment

### Local Development Deployment
The system runs locally using Uvicorn on port 8000:
```bash
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

### Serverless Vercel Deployment
The directory includes a `vercel.json` routing configuration mapping all incoming routes to `api/index.py`.
1. The backend automatically detects the `VERCEL` environment variable.
2. The database path is updated to use the temporary folder: `sqlite:////tmp/storage/database/app.db`.
3. Heavy machine learning imports are bypassed, loading mock services for embeddings, anti-spoofing, and OCR.

---

## Future Improvements

* **Production Database Migration**: Support for external databases like PostgreSQL or MySQL in production environments.
* **Additional Active Challenges**: Expand the gesture list to include actions like head tilting or distance tracking.
* **Optimized Local Embedding Models**: Integrate lightweight CPU embedding engines (like ONNX runtime) to remove mock embeddings on Vercel.
* **Enhanced Analytics**: Add visualization graphs to the admin panel tracking auth success rates and system load times.

---

## Contributing

1. Fork the project repository.
2. Create a feature branch: `git checkout -b feature/AmazingFeature`.
3. Commit your changes: `git commit -m 'Add some AmazingFeature'`.
4. Push the branch to GitHub: `git push origin feature/AmazingFeature`.
5. Open a Pull Request for review.

---

## License

Distributed under the MIT License. See `LICENSE` for more information.

---

## Acknowledgements

* [Silent-Face-Anti-Spoofing](https://github.com/Minivision/Silent-Face-Anti-Spoofing) — Core model design and anti-spoofing logic.
* [MediaPipe](https://github.com/google/mediapipe) — Fast real-time face landmark tracking.
* [face_recognition](https://github.com/ageitgey/face_recognition) — Lightweight python biometric encoding libraries.
* [Groq Cloud Platforms](https://groq.com) — Fast Llama LLM endpoint execution.
* [FAISS](https://github.com/facebookresearch/faiss) — Similarity search library.
