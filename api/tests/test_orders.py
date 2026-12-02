from datetime import datetime
from types import SimpleNamespace
import pytest
from ..controllers import order as controller


@pytest.fixture
def db_session(mocker):
    return mocker.Mock()


def test_create_order(db_session):
    order_request = SimpleNamespace(
        user_id=None,
        promo_id=None,
        promo_code=None,
        order_date=datetime(2026, 12, 2, 10, 0),
        status="PENDING",
        order_type="DELIVERY",
        total=25.00,
        tracking_number="TRK-1001",
    )

    created_order = controller.create(db_session, order_request)

    assert created_order is not None
    assert created_order.order_type == "DELIVERY"
    assert created_order.tracking_number == "TRK-1001"
    assert created_order.total == 25.00
    assert report["dishes_with_complaints"][0]["dish_name"] == "Spicy Wings"
    assert report["dissatisfaction_reasons"][0]["reason"] == "Too salty"
    assert report["dissatisfaction_reasons"][0]["tracking_number"] == "TRK-4"
