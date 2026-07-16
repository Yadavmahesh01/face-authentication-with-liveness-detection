from app.core.database import engine
from app.core.schema import init_database


init_database()
print(engine.url)
print("ALL TABLES CREATED")
