from datetime import date

from sqlalchemy import select

from app.inventory.models import Allocation, Batch, Movement, Order, OrderItem

class InvalidState(Exception):
      pass

class InsufficientStock(Exception):
      def __init__(self, shortfalls):
            super().__init__("The order cannot be fully allocated.")
            self.shortfalls = shortfalls


def allocate(session_factory, order_id, *, business_date: date, actor_id, request_id: str):
    """Reserve stock for an approved order, earliest expiry first, all or nothing."""
    with session_factory.begin() as db:  # commits on success, rolls back on error
        order = db.scalar(select(Order).where(Order.id == order_id).with_for_update())
        if order is None or order.status != "APPROVED":
            raise InvalidState()

        items = db.scalars(select(OrderItem).where(OrderItem.order_id == order_id)).all()
        batches = db.scalars(
            select(Batch)
            .where(
                Batch.warehouse_id == order.warehouse_id,
                Batch.product_id.in_([i.product_id for i in items]),
                Batch.expiry_date > business_date,
                Batch.quantity_on_hand > Batch.quantity_reserved,
            )
            .order_by(Batch.product_id, Batch.expiry_date, Batch.received_at, Batch.id)
            .with_for_update()
        ).all()

        plan, shortfalls = [], []
        for item in items:
            needed = item.quantity
            for batch in (b for b in batches if b.product_id == item.product_id):
                take = min(needed, batch.quantity_on_hand - batch.quantity_reserved)
                if take:
                    plan.append((item, batch, take))
                    needed -= take
            if needed:
                shortfalls.append({"product_id": str(item.product_id),
                                   "requested": item.quantity,
                                   "available": item.quantity - needed,
                                   "shortfall": needed})
        if shortfalls:
            raise InsufficientStock(shortfalls)

        result = []
        for item, batch, take in plan:
            batch.quantity_reserved += take
            allocation = Allocation(order_item_id=item.id, batch_id=batch.id, quantity=take)
            db.add(allocation)
            db.flush()
            db.add(Movement(batch_id=batch.id, movement_type="RESERVE", quantity=take,
                            delta_on_hand=0, delta_reserved=take, allocation_id=allocation.id,
                            actor_id=actor_id, request_id=request_id))
            result.append(allocation)
        order.status = "ALLOCATED"
    return result
