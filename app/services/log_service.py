from pathlib import Path
from datetime import datetime


class LogService:

    LOG_FILE = (
        Path("storage/logs/auth.log")
    )

    @classmethod
    def save(
        cls,
        user_id,
        result
    ):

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