# Stockroom - Inventory Manager

A small warehouse/stock management web app I built to put everything I had been
learning separately - Python, SQL, Flask, HTML/CSS and a bit of JavaScript -
into one project instead of another to-do list.

You log in, add products, and change their stock. The important rule is that
quantities are never edited directly: every change writes a row into a
`stock_movements` table, so the product page can show *why* the stock went up or
down. The dashboard then reads those numbers back with SQL aggregates.

![no screenshot yet - run it locally with the demo data]()

## Features

- Log in / register (passwords hashed with Werkzeug, sessions handled by Flask)
- Products CRUD with server-side validation (SKU format, prices, quantities)
- Stock adjustments with a reason (Sale, Purchase, Return, Damage, Correction)
- Full movement history per product, plus recent activity on the dashboard
- Low stock warnings based on a per-product reorder level
- Search, category filter, sorting - live via `fetch()`, and still working with
  JavaScript disabled because the same filters are a normal GET form
- Dashboard totals: number of products, units in stock, stock value, and stock
  value grouped by category (plain CSS bars, no chart library)
- Small JSON API (`/api/...`) that the frontend consumes
- 37 pytest tests covering validation, services, and the HTTP routes

## Technologies

Python 3.10+ · Flask 3 · SQLite (`sqlite3`, raw SQL) · Jinja2 · HTML5 · CSS3 ·
vanilla JavaScript (`fetch`, no framework) · pytest

I deliberately did not use an ORM here. I wanted to practise writing the SQL
myself - joins, `GROUP BY`, aggregate functions - because that is the part I
felt weakest at.

## Installation

```bash
git clone https://github.com/<your-username>/flask-inventory-manager.git
cd flask-inventory-manager

python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

export FLASK_APP=run.py          # Windows: set FLASK_APP=run.py
flask init-db --seed             # creates inventory.db + demo products
python run.py
```

Open http://127.0.0.1:5000 and log in with **demo / demo1234**.

`flask init-db` without `--seed` gives you empty tables. Both commands drop the
existing tables first, so do not run them on data you want to keep.

For anything other than local use, set a real secret key:

```bash
export SECRET_KEY="something-long-and-random"
export DATABASE_PATH="/path/to/inventory.db"
```

## Usage

| What | Where |
| --- | --- |
| Dashboard, totals, low stock | `/` |
| Product list with filters | `/products/` |
| Add a product | `/products/new` |
| Product detail + stock form + history | `/products/<id>` |
| JSON: filtered product list | `GET /api/products?q=monitor&low=1&sort=quantity` |
| JSON: adjust stock | `POST /api/products/<id>/stock` |

Example API call (the browser sends exactly this from the product page):

```bash
curl -X POST http://127.0.0.1:5000/api/products/1/stock \
     -H "Content-Type: application/json" \
     -b cookies.txt \
     -d '{"change": -2, "reason": "Sale"}'
```

Response:

```json
{
  "id": 1, "sku": "KB-1001", "name": "Mechanical Keyboard 75%",
  "quantity": 12, "unit_price": 89.9, "stock_value": 1078.8,
  "needs_reorder": false, "category": "Keyboards"
}
```

Trying to remove more than you have gives `400`:

```json
{"error": "Only 2 units of MN-2002 in stock, cannot remove 99."}
```

## Project structure

```text
flask-inventory-manager/
├── app/
│   ├── __init__.py            # create_app(), error handlers, money filter
│   ├── config.py              # Config / TestConfig
│   ├── db.py                  # connection per request + `flask init-db`
│   ├── schema.sql             # tables, keys, constraints, indexes
│   ├── seed.sql               # demo rows
│   ├── models.py              # Product / Movement dataclasses
│   ├── validators.py          # parsing + validation of form and JSON input
│   ├── errors.py              # ValidationError, NotFoundError, ...
│   ├── repositories/          # the only place SQL is written
│   │   ├── product_repository.py
│   │   ├── movement_repository.py
│   │   └── user_repository.py
│   ├── services/              # business rules, used by the views and the tests
│   │   ├── product_service.py
│   │   ├── inventory_service.py
│   │   ├── report_service.py
│   │   └── auth_service.py
│   ├── blueprints/            # routes only: read request, call service, render
│   │   ├── auth.py
│   │   ├── dashboard.py
│   │   ├── products.py
│   │   └── api.py
│   ├── templates/
│   └── static/css, static/js
├── tests/                     # pytest, temporary SQLite file per test
├── requirements.txt
├── pytest.ini
└── run.py
```

The layering is the thing I would defend in a code review: blueprints do not
contain SQL, repositories do not contain rules, and services do not know that
Flask exists. That is why most of the tests can call the services directly.

## Database

```text
users(id PK, username UNIQUE, password_hash, created_at)
categories(id PK, name UNIQUE)
suppliers(id PK, name UNIQUE, email, phone)

products(id PK, sku UNIQUE, name, description, unit_price, quantity,
         reorder_level, category_id FK -> categories(id) ON DELETE SET NULL,
         supplier_id FK -> suppliers(id) ON DELETE SET NULL,
         created_at, updated_at)

stock_movements(id PK, product_id FK -> products(id) ON DELETE CASCADE,
                user_id FK -> users(id) ON DELETE SET NULL,
                change, reason, created_at)
```

Relationships: a category has many products, a supplier has many products, a
product has many stock movements. Deleting a category leaves its products
uncategorised; deleting a product removes its movement history (cascade).

`CHECK` constraints keep `quantity >= 0`, `unit_price >= 0` and `change <> 0`, so
even a bad script cannot write nonsense straight into the database.

## Testing

```bash
pytest            # 37 tests
pytest -v tests/test_inventory_service.py
```

Each test gets a fresh temporary SQLite file with the demo data loaded, so tests
do not depend on each other. What the tests actually check:

- validation: SKU format, `19,99` parsed as a price, zero stock change refused
- happy path: create a product, read it back, verify the joined category name
- duplicate SKU on create *and* on update
- edge case: removing exactly the last unit works, one more fails
- failure: removing more than available raises, and leaves both the quantity and
  the movement history unchanged
- routes: login required, form errors are re-displayed with the typed values,
  API returns `400` with a readable message

## What I learned

- SQLite does not enforce foreign keys unless you run `PRAGMA foreign_keys = ON`
  per connection. My cascade delete silently did nothing until I found that.
- Keeping SQL in repository modules made the tests much shorter. My first version
  had queries inside the route functions and I could not test anything without
  spinning up a request.
- Doing `SUM(quantity * unit_price)` in SQL instead of looping in Python was both
  less code and obviously faster.
- Storing movements instead of overwriting a quantity means the data can answer
  "why is this number 12?" - I only realised the value of that after I had to
  debug a wrong total.
- Building the table rows in JavaScript with `textContent` rather than
  `innerHTML`, after I tested a product literally named `<b>test</b>` and the
  page rendered it as HTML.
- `history.replaceState` so a filtered list stays shareable.

## Possible improvements

- Purchase orders (a supplier order with several products, received in parts)
- CSV import/export of the product list
- Pagination - the list loads everything, which is fine for a few hundred rows
- Move to Flask-Login and add CSRF protection (Flask-WTF) before this is exposed
  to anyone other than me
- A proper migration tool instead of `init-db` dropping the tables
- Some end-to-end tests in a browser; right now the JavaScript is only tested by
  hand
