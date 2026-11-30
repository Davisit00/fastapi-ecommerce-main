from decimal import Decimal

from fastapi import HTTPException, status
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from src.models.order import Order
from src.schemas.order import OrderCreate
from src.schemas.user import UserRead
from src.repositories import order as order_repository
from src.repositories import order_item as order_item_repository
from src.repositories import product as product_repository


def create_order(db: Session, user_id: int, payload: OrderCreate) -> Order:
    product_ids = [item.product_id for item in payload.items]

    if len(product_ids) != len(set(product_ids)):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail='No se permiten productos repetidos en la orden',
        )

    try:
        products = product_repository.get_many_for_update(db, product_ids)
        products_by_id = {product.id: product for product in products}

        missing_ids = set(product_ids) - products_by_id.keys()
        if missing_ids:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail='Uno o más productos no existen',
            )

        for item in payload.items:
            product = products_by_id[item.product_id]

            if not product.is_active:
                db.rollback()
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f'El producto {product.id} no está activo',
                )

            if product.stock < item.quantity:
                db.rollback()
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f'Stock insuficiente para el producto {product.id}',
                )

        total_amount = sum(
            (
                products_by_id[item.product_id].price * item.quantity
                for item in payload.items
            ),
            start=Decimal('0.00'),
        )

        order = order_repository.create(db, user_id, total_amount)

        for item in payload.items:
            product = products_by_id[item.product_id]

            order_item_repository.create(
                db,
                order_id=order.id,
                product_id=product.id,
                quantity=item.quantity,
                unit_price=product.price,
            )
            product.stock -= item.quantity

        order_id = order.id
        db.commit()

    except SQLAlchemyError:
        db.rollback()
        raise

    created_order = order_repository.get_by_id(db, order_id)
    if created_order is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail='No se pudo recuperar la orden creada',
        )

    return created_order


def list_orders(db: Session, current_user: UserRead) -> list[Order]:
    if current_user.role == 'admin':
        return order_repository.get_all(db)

    return order_repository.get_by_user_id(db, current_user.id)


def get_order(
    db: Session,
    order_id: int,
    current_user: UserRead,
) -> Order:
    order = order_repository.get_by_id(db, order_id)
    if order is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='La orden no existe',
        )

    if current_user.role != 'admin' and order.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail='No tienes permiso para consultar esta orden',
        )

    return order