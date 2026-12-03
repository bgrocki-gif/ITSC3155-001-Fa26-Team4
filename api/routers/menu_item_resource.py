from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..controllers import menu_item_resource as controller
from ..schemas import menu_item_resource as schema
from ..dependencies.database import get_db


router = APIRouter(
    tags=["4. Staff - Menu Item Resources"],
    prefix="/menu_item_resources"
)

# CREATE
@router.post("/", response_model=schema.MenuItemResource)
def create(request: schema.MenuItemResourceCreate, db: Session = Depends(get_db)):
    return controller.create(db=db, request=request)


# READ ALL
@router.get("/", response_model=list[schema.MenuItemResource])
def read_all(db: Session = Depends(get_db)):
    return controller.read_all(db)


# READ ONE
@router.get("/{id}", response_model=schema.MenuItemResource)
def read_one(id: int, db: Session = Depends(get_db)):
    return controller.read_one(db, id=id)


# UPDATE
@router.put("/{id}", response_model=schema.MenuItemResource)
def update(id: int, request: schema.MenuItemResourceUpdate, db: Session = Depends(get_db)):
    return controller.update(db=db, request=request, id=id)


# DELETE
@router.delete("/{id}")
def delete(id: int, db: Session = Depends(get_db)):
    return controller.delete(db=db, id=id)
