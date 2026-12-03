from decimal import Decimal
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from datetime import date

from ..controllers import payment as payment_controller
from ..dependencies.database import get_db
from ..schemas.payment import Payment as PaymentSchema
from ..schemas.payment import PaymentCreate, PaymentUpdate

router = APIRouter(
    prefix="/payments",
    tags=["10. Customer - Payments"],
)


def _to_payment_schema(payment_row) -> PaymentSchema:
    return PaymentSchema(
        payment_id=payment_row.payment_id,
        order=payment_row.order_id,
        amount=float(payment_row.amount),
        method=payment_row.method,
        card_info=payment_row.card_info,
        status=payment_row.status,
        created_at=payment_row.created_at
    )


@router.post("/", response_model=PaymentSchema, status_code=status.HTTP_201_CREATED)
def create_payment(payment_in: PaymentCreate, db: Session = Depends(get_db)):
    try:
        payment = payment_controller.create_payment(db=db, payment_in=payment_in)
        return _to_payment_schema(payment)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))


@router.get("/", response_model=List[PaymentSchema])
def list_payments(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    order_id: Optional[int] = Query(default=None, gt=0),
    status_filter: Optional[str] = Query(default=None, alias="status"),
    db: Session = Depends(get_db),
):
    payments = payment_controller.get_payments(
        db=db,
        skip=skip,
        limit=limit,
        order_id=order_id,
        status=status_filter,
    )
    return [_to_payment_schema(p) for p in payments]


@router.get("/summary/total", response_model=dict)
def get_payment_total(
    status_filter: str = Query(default="COMPLETED", alias="status"),
    db: Session = Depends(get_db),
):
    total: Decimal = payment_controller.get_total_paid_amount(db=db, status=status_filter)
    return {"status": status_filter, "total_amount": float(total)}


@router.get("/{payment_id}", response_model=PaymentSchema)
def get_payment(payment_id: int, db: Session = Depends(get_db)):
    payment = payment_controller.get_payment_by_id(db=db, payment_id=payment_id)
    if not payment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Payment {payment_id} not found",
        )
    return _to_payment_schema(payment)


@router.put("/{payment_id}", response_model=PaymentSchema)
def update_payment(
    payment_id: int,
    payment_in: PaymentUpdate,
    db: Session = Depends(get_db),
):
    try:
        payment = payment_controller.update_payment(
            db=db, payment_id=payment_id, payment_in=payment_in
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))

    if not payment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Payment {payment_id} not found",
        )
    return _to_payment_schema(payment)


@router.delete("/{payment_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_payment(payment_id: int, db: Session = Depends(get_db)):
    deleted = payment_controller.delete_payment(db=db, payment_id=payment_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Payment {payment_id} not found",
        )
    return None

@router.get("/total-by-date")
def get_payment_total_by_date(
    payment_date: date = Query(...),
    db: Session = Depends(get_db)
):
    return {
        "date": payment_date,
        "total": payment_controller.get_total_paid_amount_by_date(
            db, payment_date
        )
    }
