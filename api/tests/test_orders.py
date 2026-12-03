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
        customer_name="Alex Smith",
        customer_phone="704-555-0199",
        delivery_address="9201 University City Blvd",
        order_date=datetime(2026, 12, 2, 10, 0),
        status="PENDING",
        order_type=SimpleNamespace(value="DELIVERY"),
        total=25.00,
        tracking_number="TRK-1001",
        items=[],
    )

    created_order = controller.create(db_session, order_request)

    assert created_order is not None
    assert created_order.order_type == "DELIVERY"
    assert created_order.customer_name == "Alex Smith"
    assert created_order.tracking_number is not None
