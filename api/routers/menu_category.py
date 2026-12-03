from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..controllers import menu_category as controller
from ..schemas import menu_category as schema
from ..dependencies.database import get_db

router = APIRouter(
    tags=["2. Staff - Menu Categories"],
    prefix="/menu_categories"
)

@router.post("/", response_model=schema.MenuCategory)
def create(request: schema.MenuCategoryCreate, db: Session = Depends(get_db)):
    return controller.create(db=db, request=request)

@router.get("/", response_model=list[schema.MenuCategory])
def read_all(db: Session = Depends(get_db)):
    return controller.read_all(db)

@router.get("/{category_id}", response_model=schema.MenuCategory)
def read_one(category_id: int, db: Session = Depends(get_db)):
    return controller.read_one(db, category_id=category_id)

@router.put("/{category_id}", response_model=schema.MenuCategory)
def update(category_id: int,request: schema.MenuCategoryUpdate, db: Session = Depends(get_db)):
    return controller.update(
        db=db,
        request=request,
        category_id=category_id
    )

@router.delete("/{category_id}")
def delete(category_id: int,db: Session = Depends(get_db)):
    return controller.delete(db=db, category_id=category_id)
