from decimal import Decimal

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.catalog.models import FoodProduct, Supplier, Warehouse
from app.core.database import get_db
from app.core.security import require

router = APIRouter(tags=["catalogue"], dependencies=[Depends(require("ADMIN"))])


class SupplierIn(BaseModel):
    name: str = Field(min_length=1, max_length=150)


class ProductIn(BaseModel):
    sku: str = Field(min_length=1, max_length=40)
    name: str = Field(min_length=1, max_length=150)
    category: str = Field(max_length=60)
    unit: str = Field(max_length=30)


class WarehouseIn(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    latitude: Decimal = Field(ge=-90, le=90)
    longitude: Decimal = Field(ge=-180, le=180)


def save(db, row):
    db.add(row)
    db.commit()
    return {"id": row.id, "name": row.name}


@router.post("/suppliers", status_code=201)
def add_supplier(body: SupplierIn, db: Session = Depends(get_db)):
    return save(db, Supplier(**body.model_dump()))


@router.post("/products", status_code=201)
def add_product(body: ProductIn, db: Session = Depends(get_db)):
    return save(db, FoodProduct(**body.model_dump()))


@router.post("/warehouses", status_code=201)
def add_warehouse(body: WarehouseIn, db: Session = Depends(get_db)):
    return save(db, Warehouse(**body.model_dump()))