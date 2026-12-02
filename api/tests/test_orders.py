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
    assert report["dishes_with_complaints"][0]["dish_name"] == "Spicy Wings"
    assert report["dissatisfaction_reasons"][0]["reason"] == "Too salty"
    assert report["dissatisfaction_reasons"][0]["tracking_number"] == "TRK-4"
