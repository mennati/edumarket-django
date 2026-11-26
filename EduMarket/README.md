# EduMarket — Django Educational Store

## Prerequisites
- Python 3.12+
- Internet connection for installing Django
- VS Code (optional)

## Windows setup
```powershell
py -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```
Open http://127.0.0.1:8000

## Add sample data
Sign in at `/admin/`. Create categories first, then products.
Admin: http://127.0.0.1:8000/admin/

## Linux / macOS
```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

## Main features
- Product listing, search and category filter
- Product details
- Registration, login and logout
- Session-based shopping cart
- Checkout and order history
- Admin management of categories, products and orders

## Important
This is a teaching/development project, not production-ready commerce software.
Before deployment: set a secret environment variable, set DEBUG=False, configure ALLOWED_HOSTS,
use HTTPS, configure a production database and static files, review security settings, and add
payment-provider integration only through its official documentation.

## Run tests
```bash
python manage.py test
```
