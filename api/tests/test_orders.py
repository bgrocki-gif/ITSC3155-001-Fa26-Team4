from datetime import datetime
import pytest
from ..controllers import order as controller
from ..models import order as model


@pytest.fixture
def db_session(mocker):
    return mocker.Mock()


def test_create_order(db_session):
    order_data = {
        "user_id": None,
        "promo_id": None,
        "order_date": datetime(2026, 12, 2, 10, 0),
        "status": "PENDING",
        "order_type": "DELIVERY",
        "total": 25.00,
        "tracking_number": "TRK-1001",
    }

    order_object = model.Order(**order_data)

    created_order = controller.create(db_session, order_object)

    assert created_order is not None
    assert created_order.order_type == "DELIVERY"
    assert created_order.tracking_number == "TRK-1001"
    assert created_order.total == 25.00
3. Keep api/tests/test_new_features.py (Staff Workflows)
Make sure api/tests/test_new_features.py contains this exact code:

Python


from datetime import date, datetime, timedelta
from types import SimpleNamespace

import pytest
from fastapi import HTTPException

from ..controllers import order as order_controller
from ..controllers import promotion as promotion_controller
from ..controllers import review as review_controller
from ..models import order as order_model
from ..models import payment as payment_model


def _make_query_mock(db_session, first_result=None, all_result=None):
    query = db_session.query.return_value
    query.filter.return_value = query
    query.outerjoin.return_value = query
    query.join.return_value = query
    query.group_by.return_value = query
    query.order_by.return_value = query
    query.having.return_value = query
    query.limit.return_value = query
    query.first.return_value = first_result
    query.all.return_value = all_result if all_result is not None else []
    return query


def test_read_details_returns_order_items_and_payments(mocker):
    db_session = mocker.Mock()
    fake_order = SimpleNamespace(
        order_id=1,
        user_id=None,
        promo_id=None,
        order_date=datetime(2026, 12, 2, 10, 0),
        status="COMPLETED",
        order_type="DELIVERY",
        total=24.0,
        tracking_number="TRK-1",
    )
    fake_item = SimpleNamespace(order_item_id=10, order_id=1, menu_item_id=5, quantity=2)
    fake_dish = SimpleNamespace(menu_item_id=5, name="Tofu Bowl")
    fake_payment = SimpleNamespace(payment_id=3, order_id=1, amount=24.0, status="COMPLETED")

    order_q = mocker.Mock()
    order_q.filter.return_value.first.return_value = fake_order

    items_q = mocker.Mock()
    items_q.filter.return_value.all.return_value = [fake_item]

    dish_q = mocker.Mock()
    dish_q.filter.return_value.first.return_value = fake_dish

    payments_q = mocker.Mock()
    payments_q.filter.return_value.all.return_value = [fake_payment]

    db_session.query.side_effect = [order_q, items_q, dish_q, payments_q]

    details = order_controller.read_details(db_session, order_id=1)

    assert details["order"].tracking_number == "TRK-1"
    assert len(details["items"]) == 1
    assert details["items"][0]["dish_name"] == "Tofu Bowl"
    assert len(details["payments"]) == 1


def test_read_details_not_found_raises_404(mocker):
    db_session = mocker.Mock()
    _make_query_mock(db_session, first_result=None)

    with pytest.raises(HTTPException) as exc:
        order_controller.read_details(db_session, order_id=999)

    assert exc.value.status_code == 404


def test_daily_revenue_sums_completed_payments(mocker):
    db_session = mocker.Mock()
    query = _make_query_mock(
        db_session,
        all_result=[
            SimpleNamespace(amount=15.50, status="COMPLETED"),
            SimpleNamespace(amount=10.00, status="PAID"),
        ],
    )

    result = order_controller.daily_revenue(db_session, target_date=date(2026, 12, 2))

    assert result == {"date": "2026-12-02", "total_revenue": 25.5}
    query.join.assert_called_once_with(
        order_model.Order,
        payment_model.Payment.order_id == order_model.Order.order_id,
    )


def test_read_by_date_range_filters_bounds(mocker):
    db_session = mocker.Mock()
    expected_orders = [SimpleNamespace(order_id=1)]
    query = _make_query_mock(db_session, all_result=expected_orders)

    start = date(2026, 12, 1)
    end = date(2026, 12, 2)
    result = order_controller.read_by_date_range(db_session, start_date=start, end_date=end)

    assert result == expected_orders
    assert query.filter.call_count == 2


def test_validate_promotion_code_rejects_expired(mocker):
    db_session = mocker.Mock()
    expired_promo = SimpleNamespace(
        promo_id=1,
        promo_code="EXPIRED10",
        discount_percent=10,
        expiry_date=date.today() - timedelta(days=1),
    )
    _make_query_mock(db_session, first_result=expired_promo)

    with pytest.raises(HTTPException) as exc:
        promotion_controller.validate_code(db_session, promo_code="EXPIRED10")

    assert exc.value.status_code == 400
    assert "expired" in exc.value.detail.lower()


def test_read_active_promotions_filters_out_expired(mocker):
    db_session = mocker.Mock()
    today = date.today()
    active_promo = SimpleNamespace(
        promo_id=1, promo_code="ACTIVE15", discount_percent=15, expiry_date=today + timedelta(days=5)
    )
    expired_promo = SimpleNamespace(
        promo_id=2, promo_code="OLD20", discount_percent=20, expiry_date=today - timedelta(days=2)
    )
    _make_query_mock(db_session, all_result=[active_promo, expired_promo])

    active = promotion_controller.read_active(db_session)

    assert [p.promo_code for p in active] == ["ACTIVE15"]


def test_dissatisfaction_insights_returns_expected_sections(mocker):
    db_session = mocker.Mock()

    least_pop_q = mocker.Mock()
    least_pop_q.outerjoin.return_value.group_by.return_value.order_by.return_value.limit.return_value.all.return_value = [
        SimpleNamespace(menu_item_id=2, name="Plain Rice", total_ordered=1)
    ]

    low_rated_q = mocker.Mock()
    low_rated_q.join.return_value.join.return_value.filter.return_value.group_by.return_value.order_by.return_value.limit.return_value.all.return_value = [
        SimpleNamespace(menu_item_id=3, name="Spicy Wings", avg_rating=2.0, complaint_count=1)
    ]

    complaints_q = mocker.Mock()
    complaints_q.outerjoin.return_value.filter.return_value.order_by.return_value.all.return_value = [
        (
            SimpleNamespace(
                review_id=7,
                order_id=4,
                rating=2.0,
                comment="Too salty",
                date=date(2026, 12, 2),
            ),
            "TRK-4",
        )
    ]

    db_session.query.side_effect = [least_pop_q, low_rated_q, complaints_q]

    report = review_controller.dissatisfaction_insights(db_session, max_rating=3.0, limit=10)

    assert report["less_popular_dishes"][0]["dish_name"] == "Plain Rice"
    assert report["dishes_with_complaints"][0]["dish_name"] == "Spicy Wings"
    assert report["dissatisfaction_reasons"][0]["reason"] == "Too salty"
    assert report["dissatisfaction_reasons"][0]["tracking_number"] == "TRK-4"
