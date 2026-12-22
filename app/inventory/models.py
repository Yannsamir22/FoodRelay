import uuid
from datetime import date, datetime

from sqlalchemy import CheckConstraint as Check 
from sqlalchemy import ForeignKey as FK
from sqlalchemy import Index, String, UniqueConstraint, func, text
from sqlalchemy.orm import Mapped, mapped_column as col

from app.core.database import Base

def pk():
      return col(primary_key=True, default=uuid.uuid4)

class Batch(Base):
      __tablename__ = "batches"
      __table_args__ = (
            Check("quantity_received > 0"),
            Check("quantity_on_hand >= 0"),
            Check("quantity_reserved BETWEEN 0 AND quantity_on_hand"),
            UniqueConstraint("warehouse_id", "supplier_id", "product_id", "batch_code"),
            Index("ix_batches_frfo", "warehouse_id", "product_id", "expiry_date", "received_at", "id")
      )
      id: Mapped[uuid.UUID] = pk()
      product_id: Mapped[uuid.UUID]
      warehouse_id: Mapped[uuid.UUID]
      supplier_id: Mapped[uuid.UUID]
      batch_code: Mapped[str] = col(String(60))
      expiry_date: Mapped[date]
      received_at: Mapped[datetime] = col(server_default=func.now())
      quantity_received: Mapped[int]
      quantity_on_hand: Mapped[int]
      quantity_reserved: Mapped[int] = col(default=0)
      
class Order(Base):
      __tablename__ = "orders"
      id: Mapped[uuid.UUID] = pk()
      warehouse_id: Mapped[uuid.UUID]
      status: Mapped[str] = col(String(24), default="PENDING_APPROVAL")
      
class OrderItem(Base):
    __tablename__ = "order_items"
    __table_args__ = (Check("quantity > 0"), UniqueConstraint("order_id", "product_id"))
    id: Mapped[uuid.UUID] = pk()
    order_id: Mapped[uuid.UUID] = col(FK("orders.id"))
    product_id: Mapped[uuid.UUID]
    quantity: Mapped[int]

class Allocation(Base):
    __tablename__ = "allocations"
    __table_args__ = (
        Check("quantity > 0"),
        Check("status IN ('RESERVED','RELEASED','DISPATCHED')"),
        Index("uq_allocation_active", "order_item_id", "batch_id", unique=True,
              postgresql_where=text("status <> 'RELEASED'")),
    )
    id: Mapped[uuid.UUID] = pk()
    order_item_id: Mapped[uuid.UUID] = col(FK("order_items.id"))
    batch_id: Mapped[uuid.UUID] = col(FK("batches.id"), index=True)
    quantity: Mapped[int]
    status: Mapped[str] = col(String(12), default="RESERVED")


class Movement(Base):
    __tablename__ = "inventory_movements"
    __table_args__ = (Check("quantity > 0"),)
    id: Mapped[uuid.UUID] = pk()
    batch_id: Mapped[uuid.UUID] = col(FK("batches.id"))
    movement_type: Mapped[str] = col(String(20))
    quantity: Mapped[int]
    delta_on_hand: Mapped[int]
    delta_reserved: Mapped[int]
    allocation_id: Mapped[uuid.UUID | None] = col(FK("allocations.id"))
    actor_id: Mapped[uuid.UUID]
    request_id: Mapped[str] = col(String(64))
    created_at: Mapped[datetime] = col(server_default=func.now())
