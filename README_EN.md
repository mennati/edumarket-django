# EduMarket — Persian Learning Store

EduMarket is a Django-powered e-commerce portfolio project for books and educational products. It features a Persian RTL storefront, searchable and filterable catalog, authentication, session-based cart, transactional order creation, inventory checks, order history, and Django Admin.

## Features
- Product catalog with search, category filters, sorting, and pagination
- Product detail pages with optional images and related products
- Sign-up, login, and logout using Django authentication
- Session-based shopping cart with quantity and stock validation
- Transactional checkout with immutable order-item price/name snapshots
- Per-user order history and ownership-protected order detail pages
- Persian Django Admin
- SQLite by default; PostgreSQL configuration through environment variables
- Automated tests for catalog, cart, authentication, and checkout

## Stack
Python 3.12+, Django 6.1.3, SQLite/PostgreSQL, Pillow, HTML, CSS, responsive RTL UI.

## Quick start

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
# Copy .env.example to .env and set SECRET_KEY / DEBUG
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open http://127.0.0.1:8000/ and the admin at http://127.0.0.1:8000/admin/.

## Tests

```bash
python manage.py check
python manage.py test
python manage.py makemigrations --check --dry-run
```

## Scope
This is a portfolio implementation, not a production-ready commerce platform. Real payment processing, shipping integrations, refunds, coupon management, transactional email, production deployment, and load/security testing are not included. Never commit `.env`, secrets, real customer data, or local database files.

See [README فارسی](README.md) for the full Persian setup and project documentation.

## REST API (v1)

The versioned API is available under `/api/v1/`.

| Method | Endpoint | Access | Description |
|---|---|---|---|
| GET | `/api/v1/categories/` | Public | Active categories |
| GET | `/api/v1/products/` | Public | Paginated product catalog |
| GET | `/api/v1/products/{slug}/` | Public | Product details |
| POST | `/api/v1/auth/register/` | Public, throttled | Register and receive a token |
| POST | `/api/v1/auth/token/` | Public, throttled | Obtain an authentication token |
| POST | `/api/v1/auth/logout/` | Authenticated | Revoke the current user token |
| GET/POST | `/api/v1/orders/` | Authenticated | List own orders / create an order |
| GET | `/api/v1/orders/{uuid}/` | Order owner | Retrieve an owned order |

Use `Authorization: Token YOUR_TOKEN` for authenticated requests. Product listing supports `search`, `category`, `featured`, `ordering`, `page`, and `page_size`. Order creation accepts product IDs and quantities only; prices are always calculated server-side and inventory is revalidated transactionally. See the Persian README for request examples and implementation notes.
