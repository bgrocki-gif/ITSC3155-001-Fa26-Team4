from datetime import date, datetime, timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from api.dependencies.database import Base, get_db
from api.main import app
from api.models import menu_item, order, order_item, payment, promotion, review


SQLALCHEMY_DATABASE_URL = "sqlite://"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture()
def client():
    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=engine)


def _seed_order_and_items(db, order_dt: datetime, total: float = 25.00, tracking: str = "TRK-100"):
    new_order = order.Order(
        user_id=None,
        promo_id=None,
        order_date=order_dt,
        status="COMPLETED",
        order_type="DELIVERY",
        total=total,
        tracking_number=tracking,
    )
    db.add(new_order)
    db.commit()
    db.refresh(new_order)

    dish1 = menu_item.MenuItem(name="Veggie Bowl", price=12.50)
    dish2 = menu_item.MenuItem(name="Rarely Ordered Soup", price=8.00)
    db.add_all([dish1, dish2])
    db.commit()
    db.refresh(dish1)
    db.refresh(dish2)

    item1 = order_item.OrderItem(
        order_id=new_order.order_id,
        menu_item_id=dish1.menu_item_id,
        quantity=2,
    )
    db.add(item1)
    db.commit()

    return new_order, dish1, dish2


def test_order_details_date_range_and_daily_revenue(client):
    db = TestingSessionLocal()
    try:
        today = date.today()
        today_dt = datetime.combine(today, datetime.min.time()).replace(hour=12)
        yesterday_dt = today_dt - timedelta(days=1)

        ord_today, dish1, _ = _seed_order_and_items(
            db, order_dt=today_dt, total=25.00, tracking="TRK-TODAY"
        )
        ord_yesterday = order.Order(
            user_id=None,
            promo_id=None,
            order_date=yesterday_dt,
            status="COMPLETED",
            order_type="TAKEOUT",
            total=15.00,
            tracking_number="TRK-YEST",
        )
        db.add(ord_yesterday)
        db.commit()
        db.refresh(ord_yesterday)

        db.add_all(
            [
                payment.Payment(
                    order_id=ord_today.order_id,
                    amount=25.00,
                    method="CARD",
                    card_info="**** 4242",
                    status="COMPLETED",
                ),
                payment.Payment(
                    order_id=ord_yesterday.order_id,
                    amount=15.00,
                    method="CARD",
                    card_info="**** 1111",
                    status="COMPLETED",
                ),
            ]
        )
        db.commit()
    finally:
        db.close()

    # Specific order details
    details_res = client.get(f"/orders/{ord_today.order_id}/details")
    assert details_res.status_code == 200
    details_data = details_res.json()
    assert details_data["order"]["tracking_number"] == "TRK-TODAY"
    assert len(details_data["items"]) == 1
    assert details_data["items"][0]["dish_name"] == dish1.name
    assert len(details_data["payments"]) == 1

    # Orders in date range (today only)
    range_res = client.get(
        "/orders/range",
        params={"start_date": today.isoformat(), "end_date": today.isoformat()},
    )
    assert range_res.status_code == 200
    range_orders = range_res.json()
    assert len(range_orders) == 1
    assert range_orders[0]["tracking_number"] == "TRK-TODAY"

    # Daily food revenue for today
    rev_res = client.get("/orders/revenue/daily", params={"target_date": today.isoformat()})
    assert rev_res.status_code == 200
    assert rev_res.json()["total_revenue"] == 25.0


def test_review_dissatisfaction_and_popularity_insights(client):
    db = TestingSessionLocal()
    try:
        ord1, dish1, dish2 = _seed_order_and_items(
            db, order_dt=datetime.now(), total=25.00, tracking="TRK-REV-1"
        )
        db.add(
            review.Review(
                user_id=None,
                order_id=ord1.order_id,
                rating=2.0,
                comment="Food arrived cold",
                date=date.today(),
            )
        )
        db.commit()
    finally:
        db.close()

    res = client.get("/reviews/insights", params={"max_rating": 3.0, "limit": 10})
    assert res.status_code == 200
    data = res.json()

    least_popular_names = [d["dish_name"] for d in data["less_popular_dishes"]]
    assert "Rarely Ordered Soup" in least_popular_names
    assert least_popular_names[0] == "Rarely Ordered Soup"

    assert any(d["dish_name"] == "Veggie Bowl" for d in data["dishes_with_complaints"])
    assert any(
        r["reason"] == "Food arrived cold" and r["tracking_number"] == "TRK-REV-1"
        for r in data["dissatisfaction_reasons"]
    )


def test_promotions_create_active_and_expiration_validation(client):
    today = date.today()
    future_date = (today + timedelta(days=7)).isoformat()
    past_date = (today - timedelta(days=1)).isoformat()

    valid_create = client.post(
        "/promotions/",
        json={
            "promo_code": "SAVE15",
            "discount_percent": 15,
            "expiry_date": future_date,
        },
    )
    assert valid_create.status_code == 200

    expired_create = client.post(
        "/promotions/",
        json={
            "promo_code": "OLD10",
            "discount_percent": 10,
            "expiry_date": past_date,
        },
    )
    assert expired_create.status_code == 200

    active_res = client.get("/promotions/active")
    assert active_res.status_code == 200
    active_codes = [p["promo_code"] for p in active_res.json()]
    assert "SAVE15" in active_codes
    assert "OLD10" not in active_codes

    ok_validate = client.get("/promotions/validate/SAVE15")
    assert ok_validate.status_code == 200
    assert ok_validate.json()["promo_code"] == "SAVE15"

    expired_validate = client.get("/promotions/validate/OLD10")
    assert expired_validate.status_code == 400
    assert "expired" in expired_validate.json()["detail"].lower()