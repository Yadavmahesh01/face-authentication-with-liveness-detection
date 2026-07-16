"""
ws_session_store.py

In-memory store for WebSocket authentication sessions.

Each session tracks:
  user_id               – employee ID (set after init message)
  stage                 - "PASSIVE" | "ACTIVE" | "RECOGNITION" | "DONE" | "FAILED"
  challenges            – list of 3 challenge strings
  current_challenge_idx – index into challenges list
  completed_challenges  – challenges that have been passed
  start_nose            – nose_point tuple when current challenge began
  start_left_eye        – left eye landmark at challenge start (for normalisation)
  start_right_eye       – right eye landmark at challenge start
  frame_buffer          – deque[FaceData], capped at FRAME_BUFFER_SIZE
  passive_total         – total frames evaluated for passive liveness
  passive_real          – frames that passed passive liveness
  challenge_start_time  – epoch float when current challenge began
"""

import time
import uuid
from collections import deque
from typing import Optional

# Maximum FaceData objects kept per session
FRAME_BUFFER_SIZE = 50

# Seconds per active challenge before timeout
CHALLENGE_TIMEOUT_SECONDS = 15

# Passive liveness thresholds
PASSIVE_REQUIRED_FRAMES = 10    # must evaluate at least this many frames before deciding
PASSIVE_REAL_RATIO      = 0.70  # ≥70% real  → PASS
PASSIVE_SPOOF_RATIO     = 0.50  # ≥50% spoof → FAIL immediately (after min frames)
#
# Early spoof detection:
# After PASSIVE_EARLY_FRAMES frames, if spoof ratio ≥ PASSIVE_EARLY_SPOOF_RATIO
# we declare SPOOF without waiting for the full PASSIVE_REQUIRED_FRAMES count.
PASSIVE_EARLY_FRAMES        = 5    # start checking for early spoof after this many frames
PASSIVE_EARLY_SPOOF_RATIO   = 0.80 # 80% fake in first 5 frames → instant spoof detected


class WsSession:
    """All mutable state for one WebSocket authentication session."""

    def __init__(self, session_id: str):
        self.session_id = session_id
        self.user_id: Optional[str] = None

        # Current pipeline stage
        # PASSIVE -> ACTIVE -> RECOGNITION -> DONE (or FAILED at any point)
        self.stage: str = "PASSIVE"

        # Active challenge tracking
        self.challenges: list = []
        self.current_challenge_idx: int = 0
        self.completed_challenges: list = []

        # Reference pose captured when a challenge begins
        self.start_nose:       Optional[tuple] = None
        self.start_left_eye:   Optional[tuple] = None
        self.start_right_eye:  Optional[tuple] = None
        self.challenge_start_time: Optional[float] = None

        # Rolling buffer of FaceData objects (one per processed frame)
        self.frame_buffer: deque = deque(maxlen=FRAME_BUFFER_SIZE)

        # Passive liveness accumulators
        self.passive_total: int = 0
        self.passive_real:  int = 0

    # ------------------------------------------------------------------
    # Properties
    # ------------------------------------------------------------------

    @property
    def current_challenge(self) -> Optional[str]:
        if self.current_challenge_idx < len(self.challenges):
            return self.challenges[self.current_challenge_idx]
        return None

    @property
    def challenge_timed_out(self) -> bool:
        if self.challenge_start_time is None:
            return False
        return (time.time() - self.challenge_start_time) > CHALLENGE_TIMEOUT_SECONDS

    @property
    def challenge_time_remaining(self) -> float:
        if self.challenge_start_time is None:
            return float(CHALLENGE_TIMEOUT_SECONDS)
        remaining = CHALLENGE_TIMEOUT_SECONDS - (time.time() - self.challenge_start_time)
        return max(0.0, remaining)

    @property
    def passive_ratio(self) -> float:
        if self.passive_total == 0:
            return 0.0
        return self.passive_real / self.passive_total

    def passive_ready(self) -> bool:
        """Returns True when enough real frames accumulated to PASS liveness."""
        return (
            self.passive_total >= PASSIVE_REQUIRED_FRAMES
            and self.passive_ratio >= PASSIVE_REAL_RATIO
        )

    def passive_spoof_detected(self) -> bool:
        """
        Returns True when spoof should be declared immediately.

        Two conditions (either triggers):
          1. Early detection:  after PASSIVE_EARLY_FRAMES, if spoof ratio
             is very high (≥ PASSIVE_EARLY_SPOOF_RATIO) → instant fail.
          2. Full evaluation:  after PASSIVE_REQUIRED_FRAMES, if real ratio
             is still below PASSIVE_REAL_RATIO → fail (too many fakes).
        """
        if self.passive_total == 0:
            return False

        spoof_ratio = 1.0 - self.passive_ratio

        # Early detection: 5+ frames and ≥80% are fake
        if (
            self.passive_total >= PASSIVE_EARLY_FRAMES
            and spoof_ratio >= PASSIVE_EARLY_SPOOF_RATIO
        ):
            return True

        # Full evaluation: 10 frames done and still not enough real frames
        if (
            self.passive_total >= PASSIVE_REQUIRED_FRAMES
            and self.passive_ratio < PASSIVE_REAL_RATIO
        ):
            return True

        return False

    # ------------------------------------------------------------------
    # Mutators
    # ------------------------------------------------------------------

    def begin_challenge(self, face_data) -> None:
        """
        Capture the reference pose from face_data and start the clock.
        Clears the frame buffer so only frames from THIS challenge are used.
        """
        self.start_nose       = face_data.nose_point
        self.start_left_eye   = face_data.left_eye
        self.start_right_eye  = face_data.right_eye
        self.challenge_start_time = time.time()
        self.frame_buffer.clear()

    def advance_challenge(self) -> None:
        """Mark current challenge passed and move to next."""
        self.completed_challenges.append(self.current_challenge)
        self.current_challenge_idx += 1
        self.start_nose       = None
        self.start_left_eye   = None
        self.start_right_eye  = None
        self.challenge_start_time = None
        self.frame_buffer.clear()

    def add_face_data(self, face_data) -> None:
        """Push a FaceData object onto the rolling buffer."""
        self.frame_buffer.append(face_data)

    def face_history(self) -> list:
        """Return current buffer as an ordered list (oldest first)."""
        return list(self.frame_buffer)


class WsSessionStore:
    """Global in-memory registry of active WebSocket sessions."""

    def __init__(self):
        self._sessions: dict = {}

    def create(self) -> WsSession:
        sid = str(uuid.uuid4())
        session = WsSession(sid)
        self._sessions[sid] = session
        return session

    def get(self, session_id: str) -> Optional[WsSession]:
        return self._sessions.get(session_id)

    def remove(self, session_id: str) -> None:
        self._sessions.pop(session_id, None)


# Module-level singleton
ws_session_store = WsSessionStore()
