from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..controllers import promotion as controller
from ..dependencies.database import get_db
from ..schemas import promotion as schema

router = APIRouter(
    tags=["6. Staff - Promotions"],
    prefix="/promotions",
)


# CREATE
@router.post("/", response_model=schema.Promotion)
def create(request: schema.PromotionCreate, db: Session = Depends(get_db)):
    return controller.create(db=db, request=request)


# READ ALL
@router.get("/", response_model=list[schema.Promotion])
def read_all(db: Session = Depends(get_db)):
    return controller.read_all(db)


# READ ACTIVE / NON-EXPIRED
@router.get("/active", response_model=list[schema.Promotion])
def read_active(db: Session = Depends(get_db)):
    return controller.read_active(db)


# VALIDATE CODE
@router.get("/validate/{promo_code}", response_model=schema.Promotion)
def validate_code(promo_code: str, db: Session = Depends(get_db)):
    return controller.validate_code(db=db, promo_code=promo_code)


# READ ONE
@router.get("/{promo_id}", response_model=schema.Promotion)
def read_one(promo_id: int, db: Session = Depends(get_db)):
    return controller.read_one(db, promo_id=promo_id)


# UPDATE
@router.put("/{promo_id}", response_model=schema.Promotion)
def update(promo_id: int, request: schema.PromotionUpdate, db: Session = Depends(get_db)):
    return controller.update(
        db=db,
        request=request,
        promo_id=promo_id,
    )


# DELETE
@router.delete("/{promo_id}")
def delete(promo_id: int, db: Session = Depends(get_db)):
    return controller.delete(db=db, promo_id=promo_id)
