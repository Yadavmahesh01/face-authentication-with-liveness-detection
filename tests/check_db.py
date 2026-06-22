from app.core.database import engine
from sqlalchemy import inspect

inspector = inspect(engine)

print("\nTABLES:\n")

for table in inspector.get_table_names():
    print(table)