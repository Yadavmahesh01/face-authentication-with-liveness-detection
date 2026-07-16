from sqlalchemy import inspect, text
from sqlalchemy.schema import CreateIndex

from app.core.database import Base, engine


def import_models():
    from app.models.application import Application  # noqa: F401
    from app.models.auth_log import AuthLog  # noqa: F401
    from app.models.bank_statement import BankStatement  # noqa: F401
    from app.models.face_profile import FaceProfile  # noqa: F401
    from app.models.login_session import LoginSession  # noqa: F401
    from app.models.security_audit import SecurityAudit  # noqa: F401
    from app.models.transaction import Transaction  # noqa: F401
    from app.models.user import User  # noqa: F401


def _quote_identifier(name):
    return '"' + name.replace('"', '""') + '"'


def _column_definition(column):
    column_type = column.type.compile(dialect=engine.dialect)
    definition = f"{_quote_identifier(column.name)} {column_type}"

    if not column.nullable and column.default is not None and column.default.is_scalar:
        definition += f" DEFAULT {repr(column.default.arg)}"

    if not column.nullable and column.default is None and column.server_default is None:
        definition += " NOT NULL"

    return definition


def _sync_sqlite_columns():
    if engine.dialect.name != "sqlite":
        return

    inspector = inspect(engine)
    existing_tables = set(inspector.get_table_names())

    with engine.begin() as connection:
        for table in Base.metadata.sorted_tables:
            if table.name not in existing_tables:
                continue

            existing_columns = {
                column["name"]
                for column in inspector.get_columns(table.name)
            }

            for column in table.columns:
                if column.name in existing_columns:
                    continue

                statement = (
                    f"ALTER TABLE {_quote_identifier(table.name)} "
                    f"ADD COLUMN {_column_definition(column)}"
                )
                connection.execute(text(statement))

            for index in table.indexes:
                connection.execute(CreateIndex(index, if_not_exists=True))


def init_database():
    import_models()
    Base.metadata.create_all(bind=engine)
    _sync_sqlite_columns()
