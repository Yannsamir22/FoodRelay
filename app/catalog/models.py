import uuid
from decimal import Decimal

from sqlalchemy import CheckConstraint, ForeignKey, Numeric, String, true
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.core.mixins import Id, Timestamps


class Warehouse(Id, Timestamps, Base):
    __tablename__ = "warehouses"
    __table_args__ = (
        CheckConstraint("latitude BETWEEN -90 AND 90", name="ck_warehouses_lat"),
        CheckConstraint("longitude BETWEEN -180 AND 180", name="ck_warehouses_lon"),
    )
    name: Mapped[str] = mapped_column(String(120), unique=True)
    latitude: Mapped[Decimal] = mapped_column(Numeric(9, 6))
    longitude: Mapped[Decimal] = mapped_column(Numeric(9, 6))
    is_active: Mapped[bool] = mapped_column(server_default=true())


class WarehouseStaff(Base):
    __tablename__ = "warehouse_staff"
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"), primary_key=True)
    warehouse_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("warehouses.id"), primary_key=True)


class Supplier(Id, Timestamps, Base):
    __tablename__ = "suppliers"
    name: Mapped[str] = mapped_column(String(150), unique=True)
    contact_email: Mapped[str | None] = mapped_column(String(254))
    phone: Mapped[str | None] = mapped_column(String(30))
    is_active: Mapped[bool] = mapped_column(server_default=true())


class FoodProduct(Id, Timestamps, Base):
    __tablename__ = "food_products"
    __table_args__ = (CheckConstraint("reorder_level >= 0", name="ck_products_reorder"),)
    sku: Mapped[str] = mapped_column(String(40), unique=True)
    name: Mapped[str] = mapped_column(String(150))
    category: Mapped[str] = mapped_column(String(60))
    unit: Mapped[str] = mapped_column(String(30))
    reorder_level: Mapped[int | None]
    is_active: Mapped[bool] = mapped_column(server_default=true())