Watch the [FastAPI Uvicorn Setup Walkthrough](https://drive.google.com/file/d/12DQsRyRuPXNEDbJvxPvP1OhT1NCXmucQ/view?usp=sharing) for a visual guide.
### Installing necessary packages:  
* `pip install fastapi`
* `pip install "uvicorn[standard]"`  
* `pip install sqlalchemy`  
* `pip install pymysql`
* `pip install pytest`
* `pip install pytest-mock`
* `pip install httpx`
* `pip install cryptography`
### Run the server:
`uvicorn api.main:app --reload`
`python -m uvicorn api.main:app --reload`
### Test API by built-in docs:
[http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
### Customer guide
| Question | How |
|---|---|
| Place an order without an account | `POST /orders/` with `customer_name`, `customer_phone` and `items` (`[{"item_id": 1, "quantity": 2}]`). `user_id` is optional. Prices, total and tracking number are filled in by the server. |
| Pay for an order | `POST /payments/` with `order` (the `order_id` from your order), `amount`, `method` and optional `card_info`. |
| Takeout or delivery | Set `order_type` to `TAKEOUT` (default) or `DELIVERY` on `POST /orders/`. Delivery requires `delivery_address`. |
| Track an order | `GET /orders/track/{tracking_number}` |
| Search food (e.g. vegetarian) | `GET /menu_items/search?tag=vegetarian`. Also supports `q` (text in name/description/ingredients), `category_id`, `max_price`, `available_only`. Menu items carry comma-separated `dietary_tags`. |
| Rate and review a dish | `POST /reviews/` with your `tracking_number`, the `item_id` of a dish from that order, `rating` (1-5) and `comment`. Others can read them at `GET /reviews/dish/{item_id}`. |
| Apply a promo code | Pass `promo_code` on `POST /orders/`; the discount is applied to the total. Check a code first with `GET /promotions/validate/{promo_code}`. |

### Upgrading an existing database
`create_all` does not add columns to tables that already exist. Either drop and recreate the database, or run:
```sql
ALTER TABLE orders ADD COLUMN customer_name VARCHAR(100) NULL, ADD COLUMN customer_phone VARCHAR(50) NULL, ADD COLUMN delivery_address VARCHAR(255) NULL;
ALTER TABLE menu_items ADD COLUMN dietary_tags VARCHAR(255) NULL;
ALTER TABLE reviews ADD COLUMN item_id INT NULL, ADD COLUMN reviewer_name VARCHAR(100) NULL, ADD CONSTRAINT fk_reviews_item FOREIGN KEY (item_id) REFERENCES menu_items(item_id);
```
