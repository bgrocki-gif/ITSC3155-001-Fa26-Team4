from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from ..controllers import review as controller
from ..dependencies.database import get_db
from ..schemas import review as schema

router = APIRouter(
    tags=["11. Customer - Reviews"],
    prefix="/reviews",
)


# CREATE
@router.post("/", response_model=schema.Review)
def create(request: schema.ReviewCreate, db: Session = Depends(get_db)):
    return controller.create(db=db, request=request)


# READ ALL
@router.get("/", response_model=list[schema.Review])
def read_all(db: Session = Depends(get_db)):
    return controller.read_all(db)


# DISSATISFACTION & POPULARITY INSIGHTS
@router.get("/insights")
def dissatisfaction_insights(
    max_rating: float = Query(default=3.0, ge=0.0, le=5.0),
    limit: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db),
):
    return controller.dissatisfaction_insights(
        db=db,
        max_rating=max_rating,
        limit=limit,
    )


# REVIEWS FOR A DISH
@router.get("/dish/{item_id}", response_model=schema.DishReviews)
def read_for_dish(item_id: int, db: Session = Depends(get_db)):
    return controller.read_for_dish(db=db, item_id=item_id)


# READ ONE
@router.get("/{review_id}", response_model=schema.Review)
def read_one(review_id: int, db: Session = Depends(get_db)):
    return controller.read_one(db, review_id=review_id)


# UPDATE
@router.put("/{review_id}", response_model=schema.Review)
def update(review_id: int, request: schema.ReviewUpdate, db: Session = Depends(get_db)):
    return controller.update(
        db=db,
        request=request,
        review_id=review_id,
    )


# DELETE
@router.delete("/{review_id}")
def delete(review_id: int, db: Session = Depends(get_db)):
    return controller.delete(db=db, review_id=review_id)
