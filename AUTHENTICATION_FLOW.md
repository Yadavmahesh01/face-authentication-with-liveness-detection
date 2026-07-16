# Complete Face Authentication Flow

## Overview

The authentication system follows a multi-stage pipeline to ensure secure identity verification:

```
Initial Login → Passive Liveness → Active Liveness → Final Recognition → Dashboard
```

## Stage 1: Initial Login

**Endpoint:** `POST /api/user/login`

**Input:**
- `employee_id`: User's employee ID
- `password`: Password
- `request`: IP address tracking

**Output:**
```json
{
    "success": true,
    "token": "<JWT_TOKEN>",
    "session_id": "<SESSION_ID>",
    "role": "employee",
    "face_registered": true,
    "redirect": "/ws-auth" (or "/enroll" if face not registered)
}
```

**What happens:**
- User credentials are verified
- Account status checked (approved, active)
- JWT token generated with claims: `sub`, `employee_id`, `role`, `session_id`
- If face not registered, user redirected to enrollment page

---

## Stage 2 & 3: Passive + Active Liveness (WebSocket)

**Endpoint:** `WS /api/ws-auth/stream?token=<JWT>`

**Flow:**

### 2a. PASSIVE Liveness
- User holds still while system checks for spoof/fake face
- Uses silent face anti-spoofing (10 frames required, 70% real confidence)
- **Message:** "Hold still – checking liveness…"
- **Next:** → ACTIVE stage

### 2b. ACTIVE Liveness
- User performs 3 random gesture challenges (BLINK, SMILE, TURN, NOD)
- Each challenge has 15-second timeout
- **Message:** "Challenge: BLINK" etc.
- **Next:** → DONE stage

**Stage Response:**
```json
{
    "stage": "PASSIVE" | "ACTIVE" | "DONE" | "FAILED",
    "message": "...",
    "challenge": "BLINK",
    "success": true/false,
    "user_id": "EMP001",
    "next_step": "/api/enroll/recognize",
    "next_action": "Perform final identity verification"
}
```

---

## Stage 4: Final Identity Recognition

**Endpoint:** `POST /api/enroll/recognize`

**Headers:**
```
Authorization: Bearer <JWT_TOKEN>
```

**Request:**
```
Content-Type: multipart/form-data
- image: <JPEG_IMAGE_BYTES>
```

**Output:**
```json
{
    "success": true,
    "matched": true,
    "message": "Identity verified.",
    "user_id": "EMP001",
    "can_access_dashboard": true
}
```

**What happens:**
- User's live face compared against registered face embedding
- Must match with high confidence (threshold: 0.6 distance)
- Only approved, active users can proceed
- If embedding corrupted, detailed error returned
- If face doesn't match, access denied

---

## Stage 5: Dashboard Access

**Endpoint:** `GET /api/user/dashboard-access`

**Headers:**
```
Authorization: Bearer <JWT_TOKEN>
```

**Output:**
```json
{
    "success": true,
    "user_id": "EMP001",
    "full_name": "John Doe",
    "role": "employee",
    "approved": true,
    "active": true,
    "face_registered": true,
    "can_access_dashboard": true,
    "message": "Dashboard access granted"
}
```

**What happens:**
- Final check before dashboard access
- Verifies user status: approved ✓ + active ✓ + face_registered ✓
- User can now access protected resources

---

## Complete Authentication Sequence

```
┌─────────────────────────────────────────────────────────┐
│ 1. LOGIN (POST /api/user/login)                        │
│    ├─ Verify credentials                              │
│    ├─ Check approval status                           │
│    └─ Issue JWT token with "sub" claim               │
└──────────────┬──────────────────────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────────────────────┐
│ 2. LIVENESS CHECK (WS /api/ws-auth/stream)             │
│    ├─ PASSIVE: Silent face anti-spoofing              │
│    │   └─ 10 frames, 70% real confidence              │
│    │                                                   │
│    ├─ ACTIVE: Gesture challenges (3x)                 │
│    │   ├─ BLINK (15 sec)                              │
│    │   ├─ SMILE (15 sec)                              │
│    │   └─ TURN or NOD (15 sec)                        │
│    │                                                   │
│    └─ Success → next_step: /api/enroll/recognize     │
└──────────────┬──────────────────────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────────────────────┐
│ 3. FINAL RECOGNITION (POST /api/enroll/recognize)      │
│    ├─ Capture single face image                        │
│    ├─ Compare against stored embedding                 │
│    ├─ Validate embedding integrity                     │
│    │   ├─ Size: must be 512 dimensions               │
│    │   ├─ Dtype: must be float32                      │
│    │   └─ Corrupted data handling                      │
│    └─ Return: can_access_dashboard (T/F)             │
└──────────────┬──────────────────────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────────────────────┐
│ 4. DASHBOARD ACCESS (GET /api/user/dashboard-access)   │
│    ├─ Verify: approved ✓                              │
│    ├─ Verify: active ✓                                │
│    ├─ Verify: face_registered ✓                       │
│    └─ Grant access → dashboard                        │
└─────────────────────────────────────────────────────────┘
```

---

## User Registration Flow

For new users:

```
POST /api/user/register
├─ email: user@example.com
├─ employee_id: EMP002
├─ password: ****
└─ face_image: <JPEG>
    ├─ Create user (pending approval)
    ├─ Extract face embedding
    └─ Store in DB (unapproved state)

[ADMIN APPROVAL]

POST /api/enroll/enroll (after admin approval)
├─ Verify approval status
├─ Register face with enrollment image
└─ Mark: face_registered = true
```

---

## Endpoints Summary

### User Endpoints
| Method | Endpoint | Purpose |
|--------|----------|---------|
| POST | `/api/user/login` | Initial login with password |
| POST | `/api/user/register` | Register new account |
| GET | `/api/user/profile` | Get user profile |
| GET | `/api/user/dashboard-access` | Check dashboard access |
| POST | `/api/user/verify-recognition` | Final verification |

### Enrollment & Recognition
| Method | Endpoint | Purpose |
|--------|----------|---------|
| POST | `/api/enroll/enroll` | Enroll face (after approval) |
| POST | `/api/enroll/recognize` | Final identity verification |
| POST | `/api/enroll/verify-identity` | Alias for recognize |

### WebSocket Authentication
| Method | Endpoint | Purpose |
|--------|----------|---------|
| WS | `/api/ws-auth/stream` | WebSocket for liveness checks |

### Legacy Recognition
| Method | Endpoint | Purpose |
|--------|----------|---------|
| POST | `/api/recognition/register` | Register face |
| POST | `/api/recognition/verify` | Verify face |

---

## Error Handling

### Common Errors

#### Embedding Validation Errors
```json
{
    "success": false,
    "message": "Invalid embedding size: expected 512, got 256"
}
```

#### Face Not Detected
```json
{
    "success": false,
    "message": "No face detected in the image"
}
```

#### Spoof Detection
```json
{
    "success": false,
    "message": "Spoof detected - 3/10 frames were classified as fake"
}
```

#### Identity Mismatch
```json
{
    "success": false,
    "matched": false,
    "message": "Face did not match registered user",
    "can_access_dashboard": false
}
```

---

## Security Features

✅ **JWT Token Verification**
- Tokens include `sub` claim (employee_id)
- Tokens verified before WebSocket connection

✅ **Passive Anti-Spoofing**
- 10-frame silent face detection
- 70% real confidence threshold
- Prevents presentation attacks

✅ **Active Liveness**
- User must perform gesture challenges
- Random challenge selection
- 15-second timeout per challenge

✅ **Embedding Validation**
- Size validation (512 dimensions)
- Data type validation (float32)
- Database corruption handling
- Try/except for buffer errors

✅ **Transaction Safety**
- Embedding check before image save
- Image save check before DB commit
- Rollback on database errors

✅ **Single Authentication Flow**
- One JWT per session
- Consistent token claims
- No duplicate tokens

---

## Database Schema References

### User Table
```python
employee_id: str (unique)
full_name: str
email: str (unique)
password_hash: str
role: str (admin/employee)
approved: bool
active: bool
face_registered: bool
face_embedding: bytes (512-dim float32)
image_path: str
```

### AuthLog Table
```python
user_id: str
result: str (SUCCESS/FAILED)
reason: str (optional)
time: datetime
```

### LoginSession Table
```python
employee_id: str
login_time: datetime
logout_time: datetime (nullable)
status: str (ACTIVE/CLOSED)
ip_address: str
```

---

## Next Steps for Production

- [ ] Rate limiting on authentication endpoints
- [ ] Account lockout after 5 failed attempts
- [ ] 2FA via email/SMS
- [ ] Audit logging for compliance
- [ ] Session timeout after 30 minutes
- [ ] Re-authentication for sensitive operations
- [ ] API key rotation
- [ ] CORS and CSRF protection
- [ ] SSL/TLS enforcement
- [ ] Database encryption at rest
