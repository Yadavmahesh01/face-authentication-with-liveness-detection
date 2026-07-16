from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.orm import declarative_base

from app.core.config import settings

import os

db_url = settings.DATABASE_URL
if db_url.startswith("sqlite:///"):
    path_part = db_url[len("sqlite:///"):]
    if path_part.startswith("./"):
        path_part = path_part[2:]
    if os.path.isabs(path_part):
        abs_path = path_part
    else:
        project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        abs_path = os.path.abspath(os.path.join(project_root, path_part))
    os.makedirs(os.path.dirname(abs_path), exist_ok=True)
    db_url = f"sqlite:///{abs_path}"

connect_args = (
    {"check_same_thread": False}
    if db_url.startswith("sqlite")
    else {}
)

engine = create_engine(
    db_url,
    connect_args=connect_args,
    pool_pre_ping=True,
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
