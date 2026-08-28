# Reflex Architecture

```text
Retailer / Dispatcher / Rider
             |
             v
        Django Web + DRF
             |
       Service Layer
             |
        Django ORM
             |
        PostgreSQL
```

## Domain
- User with role
- Delivery request
- DeliveryStatusHistory
- ScanConfirmation

## Core invariant
A delivery can only progress through the permitted state machine. The service layer uses database transactions and row locking before changing status or assignment.

## Future event-driven extension
```text
Django -> background job -> notification/event bus -> SMS/WhatsApp/WebSocket
```
The extension is intentionally deferred from the MVP so the current architecture stays easy to defend.
