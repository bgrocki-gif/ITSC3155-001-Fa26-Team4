import uvicorn
from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from .routers import index as indexRoute
from .models import model_loader
from .dependencies.config import conf

openapi_tags = [
    # --- STAFF WORKFLOWS (TOP, IN DEPENDENCY ORDER) ---
    {
        "name": "1. Staff - Resources",
        "description": "Step 1: Create inventory resources first.",
    },
    {
        "name": "3. Staff - Menu Categories",
        "description": "Step 2: Create menu categories.",
    },
    {
        "name": "3. Staff - Menu Items",
        "description": "Step 3: Create menu items/dishes.",
    },
    {
        "name": "4. Staff - Menu Item Resources",
        "description": "Step 4: Link resources to menu items.",
    },
    {
        "name": "2. Staff - Menus",
        "description": "Step 5: Build and manage menus.",
    },
    {
        "name": "6. Staff - Promotions",
        "description": "Step 6: Create and manage promotions.",
    },
    {
        "name": "7. Staff - Order Items",
        "description": "Step 7: Manage order items, order analytics, and review insights.",
    },
    # --- CUSTOMER WORKFLOWS (BOTTOM, IN FLOW ORDER) ---
    {
        "name": "8. Customer - Users",
        "description": "Customer user accounts / profiles.",
    },
    {
        "name": "9. Customer - Orders",
        "description": "Place orders (including guest orders and promo codes) and track order status.",
    },
    {
        "name": "10. Customer - Payments",
        "description": "Submit and view order payments.",
    },
    {
        "name": "11. Customer - Reviews",
        "description": "Submit and read reviews.",
    },
]

app = FastAPI(openapi_tags=openapi_tags)

origins = ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

model_loader.index()
indexRoute.load_routes(app)


if __name__ == "__main__":
    uvicorn.run(app, host=conf.app_host, port=conf.app_port)
