# Reflex — Django Delivery Operations MVP

This is a Django implementation of the Reflex case study for Kenyan small retailers.

## Problem
Retailers coordinate deliveries over WhatsApp/phone, creating poor visibility around assignment, status and confirmation.

## Actors
- Retailer staff: creates delivery requests.
- Dispatcher: assigns riders.
- Rider: updates status: Assigned → Picked Up → Delivered.
- Admin: manages the system.

## Stack
- Django 6.1
- Django REST Framework 3.18
- SQLite by default; PostgreSQL supported through `DATABASE_URL`
- Django admin, authentication, sessions, forms, ORM, migrations, templates and management commands

Django 6.1 is the current release series as of August 2026; Django's official site lists 6.1 as supported. DRF 3.18.x is the current release series. 

## Quick start

```bash
python -m venv .venv
# Windows
.venv\\Scripts\\Activate.ps1
# macOS/Linux
source .venv/bin/activate

pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py seed_demo
python manage.py runserver
```

Open http://127.0.0.1:8000/ and http://127.0.0.1:8000/admin/.

## Demo users
After `seed_demo`:
- `retailer1` / `retailerpass`
- `dispatcher1` / `dispatchpass`
- `rider1` / `riderpass`
- `rider2` / `riderpass`

Change passwords before any real deployment.

## Main workflow

```text
Retailer creates delivery
        ↓
Dispatcher assigns rider
        ↓
Rider marks Picked Up
        ↓
Rider marks Delivered
        ↓
Scan/confirmation recorded
```

## REST API
- `GET/POST /api/deliveries/`
- `GET/PATCH/DELETE /api/deliveries/{id}/`
- `POST /api/deliveries/{id}/assign/`
- `POST /api/deliveries/{id}/transition/`
- `GET /api/deliveries/{id}/history/`
- `POST /api/deliveries/{id}/scan_confirm/`

## Architectural decisions
The project uses a Django monolith because the current case study is primarily a transactional business workflow. Role permissions and service-layer transactions keep business rules centralised while allowing later extraction.

## Trade-offs
1. SQLite is the default for local ease; PostgreSQL should be used in production.
2. Standard synchronous HTTP is used for the MVP; realtime/WebSockets are deferred until justified by usage.
3. The app stores proof of delivery locally; object storage should replace it at production scale.
4. Assignment and status transitions use database transactions, but distributed locking/queues are not yet required by the case-study scope.

## Deliberately deferred
- Redis/Celery background jobs
- WebSockets / live rider tracking
- SMS/WhatsApp integration
- M-Pesa payment workflows
- Dedicated mobile app
- Advanced analytics

These are roadmap items, not hidden requirements.

## Test

```bash
python manage.py test
```
