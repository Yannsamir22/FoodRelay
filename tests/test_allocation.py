import os 
import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import date

import pytest
from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import sessionmaker

from app.core.database import Base
from app.inventory.models import Batch, Order, OrderItem
from app.orders.allocation import InsufficientStock, allocate

URL = os.getenv("TEST_DATABASE_URL")
pytestmark = pytest.mark.skipif(not URL, reason = "set TEST_DATABASE_URL to a throwaway database")
TODAY = date(2027, 1, 1)

@pytest.fixture
def Session():
      engine = create_engine(URL, pool_size=10)
      Base.metadata.drop_all(engine)
      Base.metadata.create_all(engine)
      yield sessionmaker(engine, expire_on_commit=False)
      engine.dispose()
      
def add_batch(db, wh, product, expiry, qty):
    batch = Batch(warehouse_id=wh, product_id=product, supplier_id=uuid.uuid4(),
                  batch_code=str(expiry), expiry_date=expiry,
                  quantity_received=qty, quantity_on_hand=qty)
    db.add(batch)
    return batch  

def add_order(db, wh, product, qty):
    order = Order(id=uuid.uuid4(), warehouse_id=wh, status="APPROVED")
    db.add(order)
    db.flush()
    db.add(OrderItem(order_id=order.id, product_id=product, quantity=qty))
    return order.id  

def run(Session, order_id):
    return allocate(Session, order_id, business_date=TODAY,
                    actor_id=uuid.uuid4(), request_id="test")


def test_earliest_expiry_first_and_expired_skipped(Session):
    wh, product = uuid.uuid4(), uuid.uuid4()
    with Session.begin() as db:
        add_batch(db, wh, product, TODAY, 50)
        late = add_batch(db, wh, product, date(2027, 6, 1), 10)
        soon = add_batch(db, wh, product, date(2027, 2, 1), 4)
        order = add_order(db, wh, product, 6)
    assert [(a.batch_id, a.quantity) for a in run(Session, order)] == [(soon.id, 4), (late.id, 2)]


def test_ten_simultaneous_requests_never_oversell(Session):
    wh, product = uuid.uuid4(), uuid.uuid4()
    with Session.begin() as db:
        add_batch(db, wh, product, date(2027, 6, 1), 25)
        orders = [add_order(db, wh, product, 10) for _ in range(10)]

    def attempt(order_id):
        try:
            run(Session, order_id)
            return True
        except InsufficientStock:
            return False

    with ThreadPoolExecutor(10) as pool:
        assert sum(pool.map(attempt, orders)) == 2
    with Session() as db:
        assert db.scalar(select(func.sum(Batch.quantity_reserved))) == 20

                  