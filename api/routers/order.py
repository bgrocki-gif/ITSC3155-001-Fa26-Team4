from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from ..controllers import order as controller
from ..dependencies.database import get_db
from ..schemas import order as schema

router = APIRouter(
    tags=["9. Customer - Orders"],
    prefix="/orders",
)


@router.post("/", response_model=schema.Order)
def create(request: schema.OrderCreate, db: Session = Depends(get_db)):
    return controller.create(db=db, request=request)


@router.get("/", response_model=list[schema.Order])
def read_all(db: Session = Depends(get_db)):
    return controller.read_all(db)


@router.get("/range", response_model=list[schema.Order])
def read_by_date_range(
    start_date: Optional[date] = Query(default=None),
    end_date: Optional[date] = Query(default=None),
    db: Session = Depends(get_db),
):
    return controller.read_by_date_range(
        db=db, start_date=start_date, end_date=end_date
    )


@router.get("/revenue/daily")
def get_daily_revenue(
    target_date: date = Query(default_factory=date.today),
    db: Session = Depends(get_db),
):
    return controller.daily_revenue(db=db, target_date=target_date)


@router.get("/track/{tracking_number}", response_model=schema.OrderTracking)
def track(tracking_number: str, db: Session = Depends(get_db)):
    return controller.track(db=db, tracking_number=tracking_number)


@router.get("/{order_id}/details")
def read_details(order_id: int, db: Session = Depends(get_db)):
    return controller.read_details(db=db, order_id=order_id)


@router.get("/{order_id}", response_model=schema.Order)
def read_one(order_id: int, db: Session = Depends(get_db)):
    return controller.read_one(db, order_id=order_id)


@router.put("/{order_id}", response_model=schema.Order)
def update(order_id: int, request: schema.OrderUpdate, db: Session = Depends(get_db)):
    return controller.update(db=db, request=request, order_id=order_id)


@router.delete("/{order_id}")
def delete(order_id: int, db: Session = Depends(get_db)):
    return controller.delete(db=db, order_id=order_id)
