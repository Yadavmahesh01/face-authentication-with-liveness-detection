from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):

    APP_NAME: str = "Face Authentication System"

    SECRET_KEY: str

    ALGORITHM: str = "HS256"

    ACCESS_TOKEN_EXPIRE_MINUTES: int = 480

    DATABASE_URL: str = "sqlite:///./storage/database/app.db"

    GROQ_API_KEY: str = ""

    GROQ_MODEL: str = "llama-3.1-8b-instant"

    LOG_PATH: str = "storage/logs/auth.log"

    FACES_DIR: str = "storage/faces"

    STATEMENTS_DIR: str = "storage/statements/original_pdf"

    MAX_UPLOAD_MB: int = 10

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore"
    )


settings = Settings()
