from pathlib import Path
from datetime import datetime
from typing import Any

from app.core.config import settings


class LogService:

    LOG_FILE = Path(settings.LOG_PATH)

    @classmethod
    def save(
        cls,
        user_id: str,
        result: str
    ) -> None:

        cls.LOG_FILE.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        with open(
            cls.LOG_FILE,
            "a",
            encoding="utf-8"
        ) as f:

            f.write(
                f"{datetime.now()} | "
                f"{user_id} | "
                f"{result}\n"
            )