from sqlalchemy import CheckConstraint, Index, String, Text, func, true
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.core.mixins import Id, Timestamps


class User(Id, Timestamps, Base):
    __tablename__ = "users"
    email: Mapped[str] = mapped_column(String(254))
    password_hash: Mapped[str] = mapped_column(Text)
    full_name: Mapped[str] = mapped_column(String(120))
    role: Mapped[str] = mapped_column(String(20))
    is_active: Mapped[bool] = mapped_column(server_default=true())

    __table_args__ = (
        CheckConstraint("role IN ('ADMIN','WAREHOUSE_MANAGER','DISPATCHER','DRIVER','CLIENT')", name="ck_users_role"),
        Index("uq_users_email", func.lower(email), unique=True),
    )