# ShopMono: a monolithic online shop (Flask)

A small online shop built **on purpose as a monolith**, so it can later be
compared with a microservices version of the same shop.

## Features
- Product catalogue stored in `data/products.json` (our "database")
- Search by keyword (name, description, category) and filter by category
- Shopping cart: add items, increase/decrease quantity, remove items
- Stock checks (you can't add more than is in stock)
- Web UI **and** a JSON API exposing the same features

## Project layout
```
monolith-shop/
├── app.py              # ALL the logic: catalogue, search, cart, UI, API
├── data/products.json  # the "database"
├── templates/          # HTML pages (Jinja2)
├── static/style.css
├── requirements.txt
└── Dockerfile
```

## Run it locally
```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:5000

## Or run it in Docker
```bash
docker build -t shop-monolith .
docker run -p 5000:5000 -e SECRET_KEY=change-me shop-monolith
```

## Try the JSON API with curl
`-c`/`-b` keep the session cookie so curl keeps using the same cart.
```bash
# Search
curl "http://127.0.0.1:5000/api/products?q=keyboard"
curl "http://127.0.0.1:5000/api/products?category=Books"

# Add 2 keyboards to the cart
curl -c jar -b jar -X POST http://127.0.0.1:5000/api/cart/items \
     -H "Content-Type: application/json" -d '{"product_id": 1, "quantity": 2}'

# Change the quantity to 5
curl -c jar -b jar -X PATCH http://127.0.0.1:5000/api/cart/items/1 \
     -H "Content-Type: application/json" -d '{"quantity": 5}'

# View the cart
curl -c jar -b jar http://127.0.0.1:5000/api/cart

# Remove the item
curl -c jar -b jar -X DELETE http://127.0.0.1:5000/api/cart/items/1
```

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/products?q=&category=` | Search products |
| GET | `/api/products/<id>` | One product |
| GET | `/api/cart` | View cart with totals |
| POST | `/api/cart/items` | Add item `{product_id, quantity}` |
| PATCH | `/api/cart/items/<id>` | Set quantity `{quantity}` (0 removes) |
| DELETE | `/api/cart/items/<id>` | Remove item |
| GET | `/health` | Health check |

## Monolith talking points for the class
1. **One deployable unit.** Changing one line of search code means
   rebuilding, retesting and redeploying the whole shop.
2. **Tight coupling.** `add_to_cart()` calls `get_product()` directly
   in memory. It's fast and simple, but the modules can't be separated.
3. **Shared failure domain.** A crash or memory leak in any feature takes
   down search, cart and UI together. There's only one `/health` check.
4. **Shared security boundary.** One process, one secret key, one set of
   dependencies. A vulnerability in any part (e.g. a vulnerable library
   used only by search) exposes everything, including cart data.
   The attack surface is easy to see, but the blast radius is large.
5. **Scaling.** You can only scale the whole app. The in-memory `CARTS`
   store also means two copies behind a load balancer would each hold
   different carts. That's why state usually has to move out of the app
   first.
6. **Upsides worth acknowledging.** One repo, one pipeline, one thing to
   scan (SAST, dependency scan, container scan), easy local debugging, and
   no network calls between components.

## Simplifications (deliberate, for teaching)
- No authentication or checkout/payment.
- No CSRF protection on forms (add Flask-WTF in a real app).
- Carts live in memory and are lost on restart.
- The JSON file is read-only, so stock isn't decremented.
