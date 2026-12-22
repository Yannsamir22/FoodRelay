import uuid
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, Request
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.catalog.models import FoodProduct, Warehouse
from app.core.database import SessionLocal, get_db
from app.core.errors import ApiError
from app.core.security import require
from app.inventory.models import Order, OrderItem
from app.orders.allocation import InsufficientStock, InvalidState, allocate

router = APIRouter(tags=["orders"])


class Line(BaseModel):
    product_id: uuid.UUID
    quantity: int = Field(gt=0)


class OrderIn(BaseModel):
    warehouse_id: uuid.UUID
    items: list[Line] = Field(min_length=1)


@router.post("/orders", status_code=201, dependencies=[Depends(require("ADMIN", "CLIENT"))])
def create(body: OrderIn, db: Session = Depends(get_db)):
    ids = [line.product_id for line in body.items]
    if len(ids) != len(set(ids)):
        raise ApiError(422, "VALIDATION_ERROR", "A product appears twice.")
    if not db.get(Warehouse, body.warehouse_id) or not all(db.get(FoodProduct, i) for i in ids):
        raise ApiError(404, "NOT_FOUND", "Warehouse or product not found.")
    order = Order(warehouse_id=body.warehouse_id)
    db.add(order)
    db.flush()
    db.add_all(OrderItem(order_id=order.id, **line.model_dump()) for line in body.items)
    db.commit()
    return {"id": order.id, "status": order.status}


@router.post("/orders/{order_id}/approve", dependencies=[Depends(require("ADMIN"))])
def approve(order_id: uuid.UUID, db: Session = Depends(get_db)):
    order = db.scalar(select(Order).where(Order.id == order_id).with_for_update())
    if not order:
        raise ApiError(404, "NOT_FOUND", "Order not found.")
    if order.status != "PENDING_APPROVAL":
        raise ApiError(409, "INVALID_STATE", "Only pending orders can be approved.")
    order.status = "APPROVED"
    db.commit()
    return {"id": order.id, "status": order.status}


@router.post("/orders/{order_id}/allocate")
def allocate_order(order_id: uuid.UUID, request: Request, user=Depends(require("ADMIN"))):
    today = datetime.now(timezone(timedelta(hours=1))).date()  # Cameroon, UTC+1
    try:
        rows = allocate(SessionLocal, order_id, business_date=today,
                        actor_id=user.id, request_id=request.state.request_id)
    except InvalidState:
        raise ApiError(409, "INVALID_STATE", "The order must be APPROVED.")
    except InsufficientStock as e:
        raise ApiError(409, "INSUFFICIENT_STOCK", str(e), e.shortfalls)
    return {"status": "ALLOCATED",
            "allocations": [{"batch_id": a.batch_id, "quantity": a.quantity} for a in rows]}