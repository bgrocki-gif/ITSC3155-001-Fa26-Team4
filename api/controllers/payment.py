from decimal import Decimal
from typing import List, Optional
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from datetime import date

from ..models.payment import Payment as PaymentModel
from ..schemas.payment import PaymentCreate, PaymentUpdate


def create_payment(db: Session, payment_in: PaymentCreate) -> PaymentModel:
    payment = PaymentModel(
        order_id=payment_in.order,
        amount=payment_in.amount,
        method=payment_in.method,
        card_info=payment_in.card_info,
        status=payment_in.status,
    )
    db.add(payment)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise ValueError(f"Invalid order {payment_in.order}: referenced order does not exist")
    db.refresh(payment)
    return payment


def get_payments(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    order_id: Optional[int] = None,
    status: Optional[str] = None,
) -> List[PaymentModel]:
    query = db.query(PaymentModel)
    if order_id is not None:
        query = query.filter(PaymentModel.order_id == order_id)
    if status is not None:
        query = query.filter(PaymentModel.status == status)
    return query.offset(skip).limit(limit).all()


def get_payment_by_id(db: Session, payment_id: int) -> Optional[PaymentModel]:
    return db.query(PaymentModel).filter(PaymentModel.payment_id == payment_id).first()


def update_payment(
    db: Session, payment_id: int, payment_in: PaymentUpdate
) -> Optional[PaymentModel]:
    payment = get_payment_by_id(db, payment_id)
    if not payment:
        return None

    update_data = payment_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(payment, field, value)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise ValueError("Invalid reference when updating payment")
    db.refresh(payment)
    return payment


def delete_payment(db: Session, payment_id: int) -> bool:
    payment = get_payment_by_id(db, payment_id)
    if not payment:
        return False

    db.delete(payment)
    db.commit()
    return True


def get_total_paid_amount(db: Session, status: str = "COMPLETED") -> Decimal:
    payments = db.query(PaymentModel).filter(PaymentModel.status == status).all()
    return sum((Decimal(str(p.amount)) for p in payments), Decimal("0.00"))

def get_total_paid_amount_by_date(db: Session, payment_date: date) -> Decimal:
    payments = db.query(PaymentModel).filter(
        PaymentModel.status == "COMPLETED"
    ).all()

    total = Decimal("0.00")

    for payment in payments:
        if payment.created_at.date() == payment_date:
            total += Decimal(str(payment.amount))

    return total
