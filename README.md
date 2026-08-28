# Reflex — Django Delivery Operations System

Reflex is a lightweight, battle-tested Django delivery operations management system engineered specifically for Kenyan small and medium-sized retailers. It replaces fragmented, informal coordination (over WhatsApp and phone calls) with a centralized, role-gated, real-time operations engine.

---

## Table of Contents

- [The Problem](#the-problem)
- [The Solution Implemented](#the-solution-implemented)
- [System Flow & Workflow](#system-flow--workflow)
- [How It Works](#how-it-works)
- [Architecture](#architecture)
- [Roles & Permissions](#roles--permissions)
- [REST API Reference](#rest-api-reference)
- [Quick Start & Setup](#quick-start--setup)
- [Testing](#testing)
- [Trade-offs](#trade-offs)
- [Product & Technical Roadmap](#product--technical-roadmap)

---

## The Problem

Small retail businesses in Kenya (electronics, apparel, FMCG, pharmacy, hardware) rely heavily on last-mile delivery services to serve local customers. Historically, delivery coordination happens over informal channels such as WhatsApp groups and phone calls.

This informal approach creates major operational friction:
1. **Zero Visibility**: Retailers cannot track whether an order has been picked up or delivered without calling riders.
2. **Duplicate Dispatching & Conflict**: Multiple riders or dispatchers pick up or assign the same package due to a lack of central state locking.
3. **Dispute Resolution Deficit**: No immutable history exists to verify when a package changed hands or who completed a delivery.
4. **Manual Confirmation Bottlenecks**: Confirming delivery relies on verbal communication or unverified screenshots, leading to lost packages and payment disputes.

---

## The Solution Implemented

Reflex solves these challenges by providing a structured, transactional delivery management monolith with both **Web UI (SSR Templates)** and a **RESTful API (Django REST Framework)**.

### Core Capabilities
- **Role-Based Workflows**: Distinct interfaces and action scopes for Retailers, Dispatchers, Riders, and Admins.
- **Strict State Machine**: Controlled status transitions (`CREATED` → `ASSIGNED` → `PICKED_UP` → `DELIVERED` / `CANCELLED`) with domain-level validation.
- **Atomic Concurrency Protection**: Service-layer database transactions utilizing row-level pessimistic locking (`select_for_update()`) to eliminate double-assignments or invalid state jumps.
- **Immutable Audit Trail**: Every status change automatically logs the actor, timestamp, previous status, next status, and optional notes.
- **Digital Confirmation Scanning**: Verification using scan tokens for delivery validation.

---

## System Flow & Workflow

```text
       +-------------------+
       |  Retailer Staff   |
       +---------+---------+
                 |
                 | 1. Creates Delivery Request (CREATED)
                 v
       +-------------------+
       |    Dispatcher     |
       +---------+---------+
                 |
                 | 2. Assigns Active Rider (ASSIGNED)
                 v
       +-------------------+
       |  Assigned Rider   |
       +---------+---------+
                 |
                 | 3. Marks Package Picked Up (PICKED_UP)
                 | 4. Delivers Package (DELIVERED)
                 v
       +-------------------+
       | Customer / Rider  |
       +---------+---------+
                 |
                 | 5. Confirms Scan Token (ScanConfirmation)
                 v
       +-------------------+
       | Terminal State /  |
       |  Audit Complete   |
       +-------------------+
```

### State Machine Transition Rules

| From Status | Allowed Target Statuses | Authorized Roles |
| :--- | :--- | :--- |
| `CREATED` | `ASSIGNED`, `CANCELLED` | Dispatcher, Admin |
| `ASSIGNED` | `PICKED_UP`, `CANCELLED` | Assigned Rider, Dispatcher, Admin |
| `PICKED_UP` | `DELIVERED` | Assigned Rider, Admin |
| `DELIVERED` | *None (Terminal)* | N/A |
| `CANCELLED` | *None (Terminal)* | N/A |

---

## How It Works

### 1. Service Layer Pattern
Instead of putting business logic inside views or ORM models directly, all state changes are funneled through central functions in `deliveries/services.py`:
- `assign_delivery(delivery, rider, actor)`
- `transition_delivery(delivery, new_status, actor, note)`
- `confirm_scan(delivery, actor, scan_token)`

### 2. Concurrency Control
To safeguard multi-user operations, service actions execute inside an `@transaction.atomic` block:
```python
@transaction.atomic
def transition_delivery(delivery, new_status, actor, note=''):
    delivery = Delivery.objects.select_for_update().get(pk=delivery.pk)
    # Validate transition against ALLOWED_TRANSITIONS
    # Update delivery & write to DeliveryStatusHistory
```

### 3. Role-Based Access Control (RBAC)
User permissions are enforced at two levels:
- **View/API Level**: Role requirements (`role_required` decorator, custom DRF permissions) prevent non-authorized roles from performing dispatch or status actions.
- **Row/Queryset Level**: Retailers only see their own deliveries; Riders only see deliveries assigned to them; Dispatchers and Admins see all deliveries.

---

## Architecture

```text
+-------------------------------------------------------------+
|                     Presentation Layer                      |
|   Django HTML Templates (SSR)   |   Django REST Framework   |
+------------------------------+------------------------------+
                               |
                               v
+-------------------------------------------------------------+
|                        Service Layer                        |
|   deliveries/services.py (@transaction.atomic + Lock)       |
+------------------------------+------------------------------+
                               |
                               v
+-------------------------------------------------------------+
|                      Domain / Data Model                    |
|   accounts.User  |  Delivery  |  StatusHistory  |  Scan     |
+------------------------------+------------------------------+
                               |
                               v
+-------------------------------------------------------------+
|                     Persistence Layer                       |
|        SQLite (Development)  |  PostgreSQL (Production)     |
+-------------------------------------------------------------+
```

### Tech Stack
- **Framework**: Django 6.1
- **API**: Django REST Framework 3.18
- **Database**: SQLite (local default), PostgreSQL (supported via `DATABASE_URL`)
- **Authentication**: Session Authentication & Basic Authentication
- **Time Zone**: `Africa/Nairobi`

---

## Roles & Permissions

| Role | Key Responsibilities |
| :--- | :--- |
| **Retailer Staff** (`RETAILER`) | Creates new delivery requests; views status of shop orders; verifies delivery confirmations. |
| **Dispatcher** (`DISPATCHER`) | Views all delivery requests; assigns riders to created orders; manages order cancellations. |
| **Rider** (`RIDER`) | Views assigned deliveries; transitions orders (`ASSIGNED` → `PICKED_UP` → `DELIVERED`). |
| **Administrator** (`ADMIN`) | Full administrative access over users, deliveries, assignments, and audit logs. |

---

## REST API Reference

Authentication via DRF Session or Basic Auth.

### Endpoints Overview

| Method | Endpoint | Description | Permitted Roles |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/deliveries/` | List deliveries (filtered by role) | Authenticated |
| `POST` | `/api/deliveries/` | Create a new delivery request | Retailer, Admin |
| `GET` | `/api/deliveries/{id}/` | Retrieve delivery detail | Authorized Owner/Rider/Staff |
| `POST` | `/api/deliveries/{id}/assign/` | Assign a rider to delivery | Dispatcher, Admin |
| `POST` | `/api/deliveries/{id}/transition/` | Update delivery state | Rider (assigned), Admin |
| `GET` | `/api/deliveries/{id}/history/` | View status audit log | Authorized Owner/Rider/Staff |
| `POST` | `/api/deliveries/{id}/scan_confirm/` | Record delivery scan token | Authenticated |

---

## Quick Start & Setup

### Prerequisites
- Python 3.10+
- virtualenv / venv

### Step-by-Step Instructions

1. **Clone the repository & set up environment**:
   ```bash
   python -m venv .venv
   
   # On Windows PowerShell:
   .venv\Scripts\Activate.ps1
   
   # On macOS/Linux:
   source .venv/bin/activate
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run database migrations**:
   ```bash
   python manage.py migrate
   ```

4. **Seed demo data**:
   ```bash
   python manage.py seed_demo
   ```

5. **Start the local server**:
   ```bash
   python manage.py runserver
   ```

6. **Access the application**:
   - Web App UI: [http://127.0.0.1:8000/](http://127.0.0.1:8000/)
   - Admin Panel: [http://127.0.0.1:8000/admin/](http://127.0.0.1:8000/admin/)

### Seeded Demo Accounts

| Username | Password | Role |
| :--- | :--- | :--- |
| `retailer1` | `retailerpass` | Retailer Staff |
| `dispatcher1` | `dispatchpass` | Dispatcher |
| `rider1` | `riderpass` | Delivery Rider |
| `rider2` | `riderpass` | Delivery Rider |

---

## Testing

Run the automated test suite covering API endpoints and service layer invariants:

```bash
python manage.py test
```

---

## Trade-offs

1. **Monolithic Architecture over Microservices**: Chosen to deliver a tight, maintainable MVP without the operational overhead of microservices, distributed tracing, or message brokers.
2. **Synchronous HTTP over WebSockets**: Standard HTTP polling/reloading keeps infrastructure simple. Live WebSockets are deferred until real-time tracking demands justify the complexity.
3. **SQLite Default vs. Production PostgreSQL**: SQLite provides a zero-config developer setup, but production requires PostgreSQL to natively support `select_for_update()` row locking.
4. **Local Proof of Delivery Files vs. Cloud Storage**: Image uploads are saved locally in `media/`. Production deployment will require S3 or Google Cloud Storage integration.

---

## Product & Technical Roadmap

### Phase 1: Communication & Automated Notifications (Short-Term)
- **SMS & WhatsApp Integration**: Automated customer alerts via Twilio/Africa's Talking when deliveries are assigned, picked up, or arriving.
- **Rider Push Notifications**: Native/PWA alerts for new job assignments.

### Phase 2: Payments & Financial Reconciliation (Medium-Term)
- **M-Pesa Express Integration (STK Push)**: Direct cash-on-delivery or pre-payment collection at retailer or customer site.
- **Rider Earnings & Payout Ledger**: Automated calculation of delivery fees and rider payouts.

### Phase 3: Real-Time Fleet & Route Optimization (Long-Term)
- **Live GPS Tracking**: Real-time rider location updates over WebSockets (Django Channels / Redis).
- **Route Batching & Dispatch Optimization**: Algorithmic grouping of nearby deliveries to maximize rider throughput.
- **Dedicated Mobile App**: Cross-platform Flutter / React Native mobile app for riders and retail staff.
