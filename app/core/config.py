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

    TEMP_DIR: str = "storage/temp"

    VECTOR_STORE_DIR: str = "storage/vectors/faiss"

    EMBEDDINGS_DIR: str = "storage/embeddings/faces"

    MAX_UPLOAD_MB: int = 10

    def __init__(self, **values):
        super().__init__(**values)
        import os
        if "VERCEL" in os.environ:
            self.DATABASE_URL = "sqlite:////tmp/storage/database/app.db"
            self.LOG_PATH = "/tmp/storage/logs/auth.log"
            self.FACES_DIR = "/tmp/storage/faces"
            self.STATEMENTS_DIR = "/tmp/storage/statements/original_pdf"
            self.TEMP_DIR = "/tmp/storage/temp"
            self.VECTOR_STORE_DIR = "/tmp/storage/vectors/faiss"
            self.EMBEDDINGS_DIR = "/tmp/storage/embeddings/faces"

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore"
    )


settings = Settings()

