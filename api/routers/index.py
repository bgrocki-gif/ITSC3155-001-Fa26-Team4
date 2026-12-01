from . import (
    order,
    order_item,
    menu,
    menu_item_resource,
    menu_item,
    menu_category,
    resource,
    user,
    promotion,
    payment,
    review
)


def load_routes(app):
    app.include_router(order.router)
    app.include_router(order_item.router)
    app.include_router(menu.router)
    app.include_router(menu_item_resource.router)
    app.include_router(menu_item.router)
    app.include_router(menu_category.router)
    app.include_router(resource.router)
    app.include_router(user.router)
    app.include_router(promotion.router)
    app.include_router(payment.router)
    app.include_router(review.router)