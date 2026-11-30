from decimal import Decimal

from sqlalchemy.orm import Session

from src.models.order_item import OrderItem


def create(
    db: Session,
    order_id: int,
    product_id: int,
    quantity: int,
    unit_price: Decimal,
) -> OrderItem:
    item = OrderItem(
        order_id=order_id,
        product_id=product_id,
        quantity=quantity,
        unit_price=unit_price,
    )
    db.add(item)
    return item