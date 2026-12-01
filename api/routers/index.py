from . import order, order_details, menu


def load_routes(app):
    app.include_router(order.router)
    app.include_router(order_details.router)

    app.include_router(menu.router)
