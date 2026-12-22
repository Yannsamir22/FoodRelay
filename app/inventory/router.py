import uuid
from datetime import date

from fastapi import APIRouter, Depends, Request
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.catalog.models import FoodProduct, Supplier, Warehouse
from app.core.database import get_db
from app.core.errors import ApiError
from app.core.security import require
from app.inventory.models import Batch, Movement

router = APIRouter(tags=["stock"])

class BatchIn(BaseModel):
      product_id: uuid.UUID
      warehouse_id: uuid.UUID
      supplier_id: uuid.UUID
      batch_code: str = Field(min_length=1, max_length=60)
      expiry_date: date
      quantity: int = Field(gt=0, le=1_000_000)
      
@router.post("/stock/batches", status_code=201)
def receive(body: BatchIn, request: Request, db: Session = Depends(get_db), user=Depends(require("ADMIN"))):
      for model, key in ((FoodProduct, body.product_id), (Warehouse, body.warehouse_id), (Supplier, body.supplier_id)):
        if not db.get(model, key):
            raise ApiError(404, "NOT_FOUND", f"{model.__name__} not found.")
      data = body.model_dump(exclude={"quantity"})
      batch = Batch(**data, quantity_received=body.quantity, quantity_on_hand=body.quantity)
      db.add(batch)
      db.flush()
      db.add(Movement(batch_id=batch.id, movement_type="RECEIPT", quantity=body.quantity,
                        delta_on_hand=body.quantity, delta_reserved=0, actor_id=user.id,
                        request_id=request.state.request_id))
      db.commit()
      return {"id": batch.id, "quantity_on_hand": batch.quantity_on_hand}

@router.get("/stock/batches", dependencies=[Depends(require("ADMIN"))])
def list_batches(db: Session = Depends(get_db)):
    rows = db.scalars(select(Batch).order_by(Batch.expiry_date)).all()
    return [{"batch_code": b.batch_code, "expiry_date": b.expiry_date,
             "on_hand": b.quantity_on_hand, "reserved": b.quantity_reserved} for b in rows]