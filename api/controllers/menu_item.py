from sqlalchemy.orm import Session
from fastapi import HTTPException, status, Response
from ..models import menu_item as model
from sqlalchemy import or_
from sqlalchemy.exc import SQLAlchemyError
from typing import Optional

def create(db: Session, request):
    new_menu_item = model.MenuItem(
        category_id=request.category_id,
        name=request.name,
        ingredients=request.ingredients,
        description=request.description,
        price=request.price,
        calories=request.calories,
        available=request.available,
        dietary_tags=request.dietary_tags
    )
    try:
        db.add(new_menu_item)
        db.commit()
        db.refresh(new_menu_item)
    except SQLAlchemyError as e:
        error = str(e.__dict__['orig'])
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error
        )

    return new_menu_item

def read_all(db: Session):
    try:
        result = db.query(model.MenuItem).all()
    except SQLAlchemyError as e:
        error = str(e.__dict__['orig'])
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error
        )
    return result

# SEARCH
def search(
    db: Session,
    q: Optional[str] = None,
    tag: Optional[str] = None,
    category_id: Optional[int] = None,
    max_price: Optional[float] = None,
    available_only: bool = True,
):
    try:
        query = db.query(model.MenuItem)
        if q:
            pattern = f"%{q}%"
            query = query.filter(or_(
                model.MenuItem.name.ilike(pattern),
                model.MenuItem.description.ilike(pattern),
                model.MenuItem.ingredients.ilike(pattern),
            ))
        if tag:
            query = query.filter(model.MenuItem.dietary_tags.ilike(f"%{tag.strip()}%"))
        if category_id is not None:
            query = query.filter(model.MenuItem.category_id == category_id)
        if max_price is not None:
            query = query.filter(model.MenuItem.price <= max_price)
        if available_only:
            query = query.filter(model.MenuItem.available.is_(True))
        result = query.all()
    except SQLAlchemyError as e:
        error = str(getattr(e, "orig", e))
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error
        )
    return result


# READ ONE
def read_one(db: Session, item_id):
    try:
        item = db.query(model.MenuItem).filter(
            model.MenuItem.item_id == item_id
        ).first()

        if not item:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Item not found!"
            )

    except SQLAlchemyError as e:
        error = str(e.__dict__['orig'])
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error
        )

    return item

def update(db: Session, item_id, request):
    try:
        item = db.query(model.MenuItem).filter(
            model.MenuItem.item_id == item_id
        )

        if not item.first():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Item not found!"
            )

        update_data = request.model_dump(exclude_unset=True)
        item.update(update_data, synchronize_session=False)
        db.commit()

    except SQLAlchemyError as e:
        error = str(e.__dict__['orig'])
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error
        )

    return item.first()

def delete(db: Session, item_id):
    try:
        item = db.query(model.MenuItem).filter(
            model.MenuItem.item_id == item_id
        )

        if not item.first():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Item not found!"
            )

        item.delete(synchronize_session=False)
        db.commit()

    except SQLAlchemyError as e:
        error = str(e.__dict__['orig'])
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error
        )

    return Response(status_code=status.HTTP_204_NO_CONTENT)
