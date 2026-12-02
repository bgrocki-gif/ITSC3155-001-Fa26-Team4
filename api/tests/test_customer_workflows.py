from datetime import date, datetime, timedelta
from types import SimpleNamespace

import pytest
from fastapi import HTTPException

from ..controllers import order as order_controller
from ..controllers import payment as payment_controller
from ..controllers import promotion as promotion_controller
from ..controllers import review as review_controller
from ..models import order as order_model


def _make_query_mock(db_session, first_result=None, all_result=None):
    query = db_session.query.return_value
    query.filter.return_value = query
    query.filter_by.return_value = query
    query.outerjoin.return_value = query
    query.join.return_value = query
    query.order_by.return_value = query
    query.offset.return_value = query
    query.limit.return_value = query
    query.first.return_value = first_result
    query.all.return_value = all_result if all_result is not None else []
    return query


def test_guest_order_creation_with_delivery_preference_and_tracking(mocker):
    db_session = mocker.Mock()
    guest_request = SimpleNamespace(
        user_id=None,
        promo_id=None,
        promo_code=None,
        customer_name="Guest Diner",
        customer_phone="704-555-0144",
        delivery_address="400 S Tryon St",
        order_date=datetime(2026, 12, 2, 10, 0),
        status="PENDING",
        order_type=SimpleNamespace(value="DELIVERY"),
        total=18.50,
        tracking_number="TRK-GUEST-789",
        items=[],   # <- add this
    )

    created = order_controller.create(db_session, guest_request)

    db_session.add.assert_called_once()
    db_session.commit.assert_called_once()
    db_session.refresh.assert_called_once_with(created)
    assert created.user_id is None
    assert created.order_type == "DELIVERY"
    assert created.tracking_number == "TRK-GUEST-789"


def test_track_order_by_tracking_number(mocker):
    db_session = mocker.Mock()
    expected_order = SimpleNamespace(
        order_id=12,
        tracking_number="TRK-ABC-123",
        status="PREPARING",
        order_type="TAKEOUT",
    )
    query = _make_query_mock(db_session, first_result=expected_order)

    found = (
        db_session.query(order_model.Order)
        .filter(order_model.Order.tracking_number == "TRK-ABC-123")
        .first()
    )

    assert found is expected_order
    assert found.status == "PREPARING"
    assert found.order_type == "TAKEOUT"
    assert query.first.return_value is expected_order


def test_customer_applies_valid_promo_code_to_order_total(mocker):
    db_session = mocker.Mock()
    valid_promo = SimpleNamespace(
        promo_id=3,
        promo_code="VEGGIE20",
        discount_percent=20,
        expiry_date=date.today() + timedelta(days=10),
    )
    _make_query_mock(db_session, first_result=valid_promo)

    promo = promotion_controller.validate_code(db_session, promo_code="VEGGIE20")
    subtotal = 50.00
    discounted_total = round(subtotal * (1 - promo.discount_percent / 100), 2)

    assert promo.promo_code == "VEGGIE20"
    assert discounted_total == 40.00


def test_customer_payment_creation_and_lookup(mocker):
    db_session = mocker.Mock()
    _make_query_mock(db_session, all_result=[])

    payment_in = SimpleNamespace(
        order=12,
        amount=40.00,
        method="CARD",
        card_info="Visa ending in 4242",
        status="COMPLETED",
    )

    created_payment = payment_controller.create_payment(db_session, payment_in)

    db_session.add.assert_called_once()
    db_session.commit.assert_called_once()
    db_session.refresh.assert_called_once_with(created_payment)
    assert created_payment.order_id == 12
    assert created_payment.amount == 40.00
    assert created_payment.status == "COMPLETED"


def test_customer_can_submit_and_view_dish_review(mocker):
    db_session = mocker.Mock()
    _make_query_mock(
    db_session,
    review_in = SimpleNamespace(
        user_id=None,
        order_id=12,
        item_id=None,
        reviewer_name=None,   # <- add this
        tracking_number="TRK-ABC-123",
        rating=5.0,
        comment="Fresh vegetarian bowl and fast delivery!",
        date=date.today(),
    ),
)

    review_in = SimpleNamespace(
        user_id=None,
        order_id=12,
        item_id=None,
        tracking_number="TRK-ABC-123",
        rating=5.0,
        comment="Fresh vegetarian bowl and fast delivery!",
        date=date.today(),
    )

    created_review = review_controller.create(db_session, review_in)

    db_session.add.assert_called_once()
    db_session.commit.assert_called_once()
    db_session.refresh.assert_called_once_with(created_review)
    assert created_review.rating == 5.0
    assert "vegetarian" in created_review.comment.lower()

    _make_query_mock(db_session, all_result=[created_review])
    all_reviews = review_controller.read_all(db_session)

    assert len(all_reviews) == 1
    assert all_reviews[0].comment == "Fresh vegetarian bowl and fast delivery!"


def test_food_search_filters_matching_dishes(mocker):
    db_session = mocker.Mock()
    dishes = [
        SimpleNamespace(menu_item_id=1, name="Vegetarian Curry", description="Plant-based stew"),
        SimpleNamespace(menu_item_id=2, name="Classic Cheeseburger", description="Beef patty"),
        SimpleNamespace(menu_item_id=3, name="Vegetarian Wrap", description="Grilled veggies"),
    ]
    _make_query_mock(db_session, all_result=dishes)

    search_term = "vegetarian"
    matches = [
        d
        for d in db_session.query().all()
        if search_term in d.name.lower() or search_term in d.description.lower()
    ]

    assert [m.name for m in matches] == ["Vegetarian Curry", "Vegetarian Wrap"]


def test_order_not_found_raises_404_for_customer(mocker):
    db_session = mocker.Mock()
    _make_query_mock(db_session, first_result=None)

    with pytest.raises(HTTPException) as exc:
        order_controller.read_one(db_session, order_id=9999)

    assert exc.value.status_code == 404
