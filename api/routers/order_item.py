from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..controllers import order_item as controller
from ..schemas import order_item as schema
from ..dependencies.database import get_db


router = APIRouter(
    tags=["7. Staff - Order Items"],
    prefix="/order_items"
)


# CREATE
@router.post("/", response_model=schema.OrderItem, description="Checks ingredient availability and deducts inventory before creating the order item.")
def create(request: schema.OrderItemCreate, db: Session = Depends(get_db)):
    return controller.create(db=db, request=request)


# READ ALL
@router.get("/", response_model=list[schema.OrderItem])
def read_all(db: Session = Depends(get_db)):
    return controller.read_all(db)


# READ ONE
@router.get("/{order_item_id}", response_model=schema.OrderItem)
def read_one(order_item_id: int, db: Session = Depends(get_db)):
    return controller.read_one(db, order_item_id=order_item_id)


# UPDATE
@router.put("/{order_item_id}", response_model=schema.OrderItem)
def update(order_item_id: int, request: schema.OrderItemUpdate, db: Session = Depends(get_db)):
    return controller.update(
        db=db,
        request=request,
        order_item_id=order_item_id
    )


# DELETE
@router.delete("/{order_item_id}")
def delete(order_item_id: int, db: Session = Depends(get_db)):
    return controller.delete(db=db, order_item_id=order_item_id)
