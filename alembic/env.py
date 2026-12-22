from alembic import context
from sqlalchemy import create_engine

from app.auth import models as auth_models  # noqa: F401
from app.catalog import models as catalog_models  # noqa: F401
from app.inventory import models as inventory_models # noqa: F401
from app.core.config import settings
from app.core.database import Base

with create_engine(settings.database_url).connect() as connection:
    context.configure(connection=connection, target_metadata=Base.metadata)
    with context.begin_transaction():
        context.run_migrations()