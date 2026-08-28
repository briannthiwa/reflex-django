# API examples

## Create
```http
POST /api/deliveries/
Authorization: Basic ...
Content-Type: application/json

{"customer_name":"Alice","customer_phone":"0712","delivery_address":"Nairobi","item_description":"Medicine"}
```

## Assign
```http
POST /api/deliveries/1/assign/
{"rider_id":3}
```

## Transition
```http
POST /api/deliveries/1/transition/
{"status":"PICKED_UP","note":"Package collected."}
```

## Confirmation
```http
POST /api/deliveries/1/scan_confirm/
{"scan_token":"DELIVERY-1"}
```
