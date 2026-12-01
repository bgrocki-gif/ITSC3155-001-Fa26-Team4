from sqlalchemy.orm import Session
from fastapi import HTTPException, status, Response
from ..models import menu_category as model
from sqlalchemy.exc import SQLAlchemyError

def create(db: Session, request):
    new_menu_category = model.MenuCategory(
        menu_id = request.menu_id,
        name=request.name
    )

    try:
        db.add(new_menu_category)
        db.commit()
        db.refresh(new_menu_category)
    except SQLAlchemyError as e:
        error = str(e.__dict__['orig'])
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error
        )
    return new_menu_category

def read_all(db: Session):
    try:
        result = db.query(model.MenuCategory).all()
    except SQLAlchemyError as e:
        error = str(e.__dict__['orig'])
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error
        )
    return result

def read_one(db: Session, category_id):
    try:
        menu_category = db.query(model.MenuCategory).filter(model.MenuCategory.category_id == category_id).first()
        if not menu_category:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Id not found!")
    except SQLAlchemyError as e:
        error = str(e.__dict__['orig'])
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=error)
    return menu_category

def update(db: Session, category_id, request):
    try:
        category = db.query(model.MenuCategory).filter(model.MenuCategory.category_id == category_id)
        if not category.first():
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found!")
        update_data = request.model_dump(exclude_unset=True)
        category.update(update_data, synchronize_session=False)
        db.commit()
    except SQLAlchemyError as e:
        error = str(e.__dict__['orig'])
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=error)
    return category.first()

def delete(db: Session, category_id):
    try:
        category = db.query(model.MenuCategory).filter(model.MenuCategory.category_id == category_id)
        if not category.first():
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found!")
        category.delete(synchronize_session=False)
        db.commit()
    except SQLAlchemyError as e:
        error = str(e.__dict__['orig'])
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=error)
    return Response(status_code=status.HTTP_204_NO_CONTENT)

