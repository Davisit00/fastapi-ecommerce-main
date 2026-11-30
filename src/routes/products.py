from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from src.db.session import get_db
from src.middlewares.auth import require_admin
from src.repositories import category as categories_repo
from src.repositories import product as products_repo
from src.schemas.product import ProductCreate, ProductRead, ProductUpdate

router = APIRouter(tags=['Products'])


@router.get('/products', response_model=list[ProductRead])
def get_products(db: Session = Depends(get_db)) -> list[ProductRead]:
    return products_repo.get_all(db)


@router.get('/products/{product_id}', response_model=ProductRead)
def get_product(
    product_id: int,
    db: Session = Depends(get_db),
) -> ProductRead:
    product = products_repo.get_by_id(db, product_id)
    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='El producto no existe',
        )
    return product


@router.post(
    '/products',
    response_model=ProductRead,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_admin)],
)
def create_product(
    product: ProductCreate,
    db: Session = Depends(get_db),
) -> ProductRead:
    if product.category_id is None:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail='El producto debe tener una categoría',
        )

    if categories_repo.get_by_id(db, product.category_id) is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='La categoría no existe',
        )

    return products_repo.create(db, product.model_dump())


@router.put(
    '/products/{product_id}',
    response_model=ProductRead,
    dependencies=[Depends(require_admin)],
)
def update_product(
    product_id: int,
    product: ProductUpdate,
    db: Session = Depends(get_db),
) -> ProductRead:
    current = products_repo.get_by_id(db, product_id)
    if current is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='El producto no existe',
        )

    changes = product.model_dump(exclude_unset=True)

    if 'category_id' in changes:
        category_id = changes['category_id']
        if category_id is None:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail='La categoría no puede estar vacía',
            )
        if categories_repo.get_by_id(db, category_id) is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail='La categoría no existe',
            )

    return products_repo.update(db, current, changes)


@router.delete(
    '/products/{product_id}',
    dependencies=[Depends(require_admin)],
)
def delete_product(
    product_id: int,
    db: Session = Depends(get_db),
) -> dict[str, str]:
    product = products_repo.get_by_id(db, product_id)
    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='El producto no existe',
        )

    products_repo.delete(db, product)
    return {'message': 'Producto eliminado'}
