from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from ..controllers import menu_item as controller
from ..schemas import menu_item as schema
from ..dependencies.database import get_db


router = APIRouter(
    tags=["4. Staff - Menu Items"],
    prefix="/menu_items"
)


# CREATE
@router.post("/", response_model=schema.MenuItem)
def create(request: schema.MenuItemCreate, db: Session = Depends(get_db)):
    return controller.create(db=db, request=request)


# READ ALL
@router.get("/", response_model=list[schema.MenuItem])
def read_all(db: Session = Depends(get_db)):
    return controller.read_all(db)


# SEARCH (e.g. /menu_items/search?tag=vegetarian)
@router.get("/search", response_model=list[schema.MenuItem])
def search(
    q: Optional[str] = Query(default=None, description="Text to match in name, description or ingredients"),
    tag: Optional[str] = Query(default=None, description="Dietary tag, e.g. vegetarian, vegan, gluten-free"),
    category_id: Optional[int] = Query(default=None),
    max_price: Optional[float] = Query(default=None, ge=0),
    available_only: bool = Query(default=True),
    db: Session = Depends(get_db),
):
    return controller.search(
        db,
        q=q,
        tag=tag,
        category_id=category_id,
        max_price=max_price,
        available_only=available_only,
    )


# READ ONE
@router.get("/{item_id}", response_model=schema.MenuItem)
def read_one(item_id: int, db: Session = Depends(get_db)):
    return controller.read_one(db, item_id=item_id)


# UPDATE
@router.put("/{item_id}", response_model=schema.MenuItem)
def update(item_id: int, request: schema.MenuItemUpdate, db: Session = Depends(get_db)):
    return controller.update(
        db=db,
        request=request,
        item_id=item_id
    )


# DELETE
@router.delete("/{item_id}")
def delete(item_id: int, db: Session = Depends(get_db)):
    return controller.delete(db=db, item_id=item_id)
