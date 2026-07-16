# Authentication Flow - Quick Reference

## Complete Authentication Pipeline

```
┌─────────────────────────────────────────────────────────────────────┐
│                    FACE AUTHENTICATION SYSTEM                       │
│                                                                     │
│  Login → Passive Liveness → Active Liveness → Recognition → Dashboard
└─────────────────────────────────────────────────────────────────────┘
```

---

## Step-by-Step Flow

### ✅ Step 1: User Login
```
POST /api/user/login
{
  "employee_id": "EMP001",
  "password": "password123"
}

Response: JWT Token + Session ID
```

**JWT Token Claims:**
```json
{
  "sub": "EMP001",
  "employee_id": "EMP001", 
  "role": "employee",
  "session_id": "sess_12345",
  "exp": <timestamp>
}
```

---

### ✅ Step 2: Passive Liveness (WebSocket)
```
WS /api/ws-auth/stream?token=<JWT>

Action: {"action": "init", "user_id": "EMP001"}
Frames: Send JPEG bytes every 100ms
Stage: PASSIVE
Duration: 10 frames needed (70% real confidence)
```

**Response:**
```json
{
  "stage": "PASSIVE",
  "message": "Hold still – checking liveness…",
  "passive_progress": {
    "frames": 5,
    "required": 10,
    "real": 4,
    "fake": 1,
    "ratio": 0.8
  }
}
```

---

### ✅ Step 3: Active Liveness (WebSocket)
```
WebSocket continues with frames...
Stage: ACTIVE
Challenges: 3x random (BLINK, SMILE, TURN, NOD)
```

**Response for each challenge:**
```json
{
  "stage": "ACTIVE",
  "message": "Challenge: BLINK",
  "challenge": "BLINK",
  "time_left": 14.5,
  "all_challenges": ["BLINK", "SMILE", "TURN"],
  "completed_challenges": []
}
```

---

### ✅ Step 4: Liveness Complete → Next Step
```
After all challenges pass...
```

**WebSocket Response:**
```json
{
  "stage": "DONE",
  "message": "Liveness verified! Proceeding to final identity recognition…",
  "success": true,
  "user_id": "EMP001",
  "next_step": "/api/enroll/recognize",
  "next_action": "Perform final identity verification"
}
```

---

### ✅ Step 5: Final Identity Recognition
```
POST /api/enroll/recognize
Headers: Authorization: Bearer <JWT>
Body: form-data with "image" (JPEG bytes)

What it does:
1. Decode the image
2. Detect face in the image
3. Extract face embedding from current image
4. Load stored embedding from database
5. Validate stored embedding (size, dtype)
6. Compare embeddings (cosine similarity)
7. Return: matched (true/false) + can_access_dashboard
```

**Request:**
```
Content-Type: multipart/form-data
image: <JPEG file bytes>
```

**Success Response:**
```json
{
  "success": true,
  "matched": true,
  "message": "Identity verified.",
  "user_id": "EMP001",
  "can_access_dashboard": true
}
```

**Failure Response:**
```json
{
  "success": false,
  "matched": false,
  "message": "Face did not match registered user",
  "user_id": "EMP001",
  "can_access_dashboard": false
}
```

---

### ✅ Step 6: Dashboard Access
```
GET /api/user/dashboard-access
Headers: Authorization: Bearer <JWT>

Checks:
✓ User is approved
✓ User is active
✓ User has face registered
✓ Recent recognition passed
```

**Response:**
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

---

## Key Security Validations

### ✅ Embedding Validation
```python
# Before using stored embedding from DB
EXPECTED_SIZE = 512
if embedding.size != EXPECTED_SIZE:
    return error("Invalid embedding size")

if embedding.dtype != np.float32:
    return error("Invalid dtype")
```

### ✅ Image Save Validation
```python
# Check cv2.imwrite() return value
success = cv2.imwrite(image_path, frame)
if not success:
    return error("Failed to save image")
```

### ✅ Transaction Safety
```python
try:
    db.commit()
except Exception as e:
    db.rollback()
    return error(f"Database error: {e}")
```

### ✅ Token Claims Consistency
```
create_access_token({
    "sub": user.employee_id,           # ← WebSocket expects this
    "employee_id": user.employee_id,   # ← Service layer uses this
    "role": user.role,
    "session_id": session.id
})
```

---

## Enrollment Flow (New Users)

```
┌─────────────────────────────────────┐
│ 1. POST /api/user/register          │
│    ├─ email, employee_id, password  │
│    ├─ face_image                    │
│    └─ User created (unapproved)     │
└──────────────┬──────────────────────┘
               │
               ▼
        ⏳ ADMIN APPROVAL
               │
               ▼
┌─────────────────────────────────────┐
│ 2. POST /api/enroll/enroll          │
│    ├─ Verify approval status        │
│    ├─ Register face embedding       │
│    └─ Set face_registered = true    │
└──────────────┬──────────────────────┘
               │
               ▼
    ✅ Can now authenticate
```

---

## Endpoint Map

### User Endpoints
| Endpoint | Method | Purpose | Auth Required |
|----------|--------|---------|---------------|
| `/api/user/login` | POST | Initial login | ❌ No |
| `/api/user/register` | POST | Register new user | ❌ No |
| `/api/user/profile` | GET | Get user info | ✅ Yes |
| `/api/user/dashboard-access` | GET | Check dashboard access | ✅ Yes |
| `/api/user/verify-recognition` | POST | Final verification | ✅ Yes |

### Enrollment & Recognition
| Endpoint | Method | Purpose | Auth Required |
|----------|--------|---------|---------------|
| `/api/enroll/enroll` | POST | Register face | ✅ Yes |
| `/api/enroll/recognize` | POST | Final identity check | ✅ Yes |
| `/api/enroll/verify-identity` | POST | Alias for recognize | ✅ Yes |

### WebSocket
| Endpoint | Purpose |
|----------|---------|
| `WS /api/ws-auth/stream?token=JWT` | Liveness checks (passive + active) |

### Legacy (Still Available)
| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/api/recognition/register` | POST | Register face (legacy) |
| `/api/recognition/verify` | POST | Verify face (legacy) |

---

## Error Scenarios & Responses

### ❌ Embedding Corrupted
```json
{
  "success": false,
  "matched": false,
  "message": "Invalid embedding size: expected 512, got 256",
  "can_access_dashboard": false
}
```

### ❌ Face Not Detected
```json
{
  "success": false,
  "matched": false,
  "message": "No face detected in the image",
  "can_access_dashboard": false
}
```

### ❌ Spoof Detected (during liveness)
```json
{
  "stage": "FAILED",
  "message": "Spoof detected — 3/10 frames were classified as fake",
  "success": false
}
```

### ❌ Challenge Timeout
```json
{
  "stage": "FAILED",
  "message": "Challenge BLINK timed out",
  "success": false
}
```

### ❌ User Not Approved
```json
{
  "success": false,
  "message": "User account is not approved yet",
  "can_access_dashboard": false
}
```

### ❌ Face Not Registered
```json
{
  "success": false,
  "message": "Face not registered for this account",
  "can_access_dashboard": false
}
```

---

## Testing Checklist

- [ ] User can login with correct password
- [ ] Invalid password returns error
- [ ] WebSocket accepts only valid JWT
- [ ] Passive liveness detects spoof
- [ ] Active liveness challenges work
- [ ] Recognition matches registered face
- [ ] Recognition rejects different face
- [ ] Corrupted embedding handled gracefully
- [ ] Database errors rollback changes
- [ ] Token claims consistent across flows
- [ ] Only approved users can proceed
- [ ] Only active users can access dashboard
- [ ] Dashboard requires face_registered = true

---

## Performance Notes

### Lazy Loading
- Face engine loaded on first use (not startup)
- Passive detector loaded on first use
- Active verifier loaded on first use
- Recognition pipeline loaded on first use

**First request:** ~2-3 seconds (model loading)
**Subsequent requests:** ~100-200ms (cached models)

### WebSocket
- Frame processing in thread pool (async)
- No blocking event loop
- Multiple concurrent connections supported

### Database
- Single transaction per enrollment
- Embedding validation before image save
- Rollback on any error

---

## Production Readiness

✅ **Security**
- JWT validation on WebSocket
- Consistent token claims ("sub" field)
- Embedding validation before use
- Spoof detection (passive + active)
- Database transaction safety

✅ **Error Handling**
- Graceful degradation on model errors
- Detailed error messages
- Rollback on database failures
- Try/except around risky operations

✅ **Type Safety**
- Full type hints on all functions
- Proper Session type annotations
- Dict/Any return types specified

✅ **Configuration**
- Log paths from config (not hardcoded)
- Embedding dimension from constant
- No duplicate logging

✅ **Logging**
- Database-only logging (no duplication)
- Audit trail for security events
- Per-user tracking

---

## Next Steps for Full Production

1. **Rate Limiting**: Add rate limits on login/recognition
2. **Account Lockout**: Lock after 5 failed attempts (15 min)
3. **Session Management**: Timeout inactive sessions (30 min)
4. **Re-authentication**: Required for sensitive operations
5. **2FA**: Email/SMS verification for additional security
6. **Compliance**: GDPR/compliance audit logging
7. **Monitoring**: Alert on multiple failed recognitions
8. **Backup**: Face embedding backup strategy
9. **Recovery**: Account recovery process
10. **Documentation**: User-facing authentication guide
