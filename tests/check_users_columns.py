from app.core.database import engine

with engine.connect() as conn:

    result = conn.exec_driver_sql(
        "PRAGMA table_info(users)"
    )

    for row in result:
        print(row)