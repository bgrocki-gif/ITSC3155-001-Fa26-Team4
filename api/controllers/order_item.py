
from sqlalchemy.orm import Session
from fastapi import HTTPException, status, Response
from sqlalchemy.exc import SQLAlchemyError

from ..models import order_item as model
from ..models import menu_item_resource as requirement_model
from ..models import resource as resource_model


def reserve_ingredients(db: Session, item_id: int, quantity: int):
    """Check stock for a menu item and deduct its ingredients.

    Does not commit; the caller commits or rolls back.
    """
    # Find the ingredients required for the menu item
    requirements = db.query(requirement_model.MenuItemResource).filter(
        requirement_model.MenuItemResource.item_id == item_id
    ).all()

    if not requirements:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No ingredient requirements found for this menu item!"
        )

    # Check whether enough of each ingredient is available
    insufficient = []
    resources_to_update = []

    for requirement in requirements:
        resource = db.query(resource_model.Resource).filter(
            resource_model.Resource.resource_id == requirement.resource_id
        ).with_for_update().first()

        if not resource:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Resource {requirement.resource_id} not found!"
            )

        required_quantity = requirement.quantity_required * quantity

        if resource.quantity < required_quantity:
            insufficient.append({
                "ingredient": resource.name,
                "required": float(required_quantity),
                "available": float(resource.quantity)
            })
        else:
            resources_to_update.append((resource, required_quantity))

    # Reject the order item if ingredients are insufficient
    if insufficient:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "message": "Insufficient ingredients to fulfill this order!",
                "insufficient_ingredients": insufficient
            }
        )

    # Deduct ingredients from inventory
    for resource, required_quantity in resources_to_update:
        resource.quantity -= required_quantity


# CREATE
def create(db: Session, request):
    try:
        reserve_ingredients(db, request.item_id, request.quantity)

        # Create the order item
        new_item = model.OrderItem(
            order_id=request.order_id,
            item_id=request.item_id,
            quantity=request.quantity,
            subtotal=request.subtotal
        )

        db.add(new_item)
        db.commit()
        db.refresh(new_item)

    except HTTPException:
        db.rollback()
        raise

    except SQLAlchemyError as e:
        db.rollback()
        error = str(getattr(e, "orig", e))
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error
        )

    return new_item


# READ ALL
def read_all(db: Session):
    try:
        result = db.query(model.OrderItem).all()

    except SQLAlchemyError as e:
        error = str(getattr(e, "orig", e))
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error
        )

    return result


# READ ONE
def read_one(db: Session, order_item_id):
    try:
        item = db.query(model.OrderItem).filter(
            model.OrderItem.order_item_id == order_item_id
        ).first()

        if not item:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Item not found!"
            )

    except SQLAlchemyError as e:
        error = str(getattr(e, "orig", e))
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error
        )

    return item


# UPDATE
def update(db: Session, order_item_id, request):
    try:
        item = db.query(model.OrderItem).filter(
            model.OrderItem.order_item_id == order_item_id
        )

        if not item.first():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Item not found!"
            )

        update_data = request.model_dump(exclude_unset=True)
        item.update(update_data, synchronize_session=False)
        db.commit()

    except HTTPException:
        db.rollback()
        raise

    except SQLAlchemyError as e:
        db.rollback()
        error = str(getattr(e, "orig", e))
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error
        )

    return item.first()


# DELETE
def delete(db: Session, order_item_id):
    try:
        item = db.query(model.OrderItem).filter(
            model.OrderItem.order_item_id == order_item_id
        )

        if not item.first():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Item not found!"
            )

        item.delete(synchronize_session=False)
        db.commit()

    except HTTPException:
        db.rollback()
        raise

    except SQLAlchemyError as e:
        db.rollback()
        error = str(getattr(e, "orig", e))
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error
        )

    return Response(status_code=status.HTTP_204_NO_CONTENT)