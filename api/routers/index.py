from . import order, order_item, menu


def load_routes(app):
    app.include_router(order.router)
    app.include_router(order_item.router)

    app.include_router(menu.router)
