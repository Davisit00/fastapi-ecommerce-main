from sqlalchemy import (
    CheckConstraint,
    Column,
    ForeignKey,
    Integer,
    Numeric,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship

from src.db.session import Base


class OrderItem(Base):
    __tablename__ = 'order_items'

    __table_args__ = (
        UniqueConstraint(
            'order_id',
            'product_id',
            name='uq_order_items_order_product',
        ),
        CheckConstraint(
            'quantity > 0',
            name='ck_order_items_quantity_positive',
        ),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    order_id = Column(Integer, ForeignKey('orders.id'), nullable=False)
    product_id = Column(Integer, ForeignKey('products.id'), nullable=False)
    quantity = Column(Integer, nullable=False)
    unit_price = Column(Numeric(10, 2), nullable=False)

    order = relationship('Order', back_populates='items')