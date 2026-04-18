# Quick Reference: Check Payout Status by Order ID

## Endpoint
```
GET /api/payout/client/check-status-by-order-id/<order_id>
```

## Quick Test with cURL

```bash
# 1. Login first
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"merchant@example.com","password":"password"}'

# Copy the access_token from response

# 2. Check payout status
curl -X GET http://localhost:5000/api/payout/client/check-status-by-order-id/YOUR_ORDER_ID \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

## Response Example

```json
{
  "success": true,
  "message": "Payout status retrieved successfully",
  "data": {
    "txn_id": "TXN123456789ABC",
    "order_id": "ORD20260403123456ABCD1234",
    "reference_id": "REF20260403123456",
    "status": "SUCCESS",
    "utr": "UTR123456789012",
    "amount": 5000.00,
    "pg_partner": "Paytouch2",
    "created_at": "2026-04-03 12:34:56",
    "completed_at": "2026-04-03 12:35:30"
  }
}
```

## Key Response Fields

- **txn_id**: Our internal transaction ID
- **order_id**: Your order ID (what you provided)
- **status**: Current status (INITIATED, PENDING, SUCCESS, FAILED)
- **utr**: Bank UTR number (available after success)
- **created_at**: When the payout was created
- **completed_at**: When the payout was completed (if applicable)

## Status Flow

```
INITIATED → PENDING → SUCCESS (with UTR)
                   ↘ FAILED
```

## Integration Steps

1. Create payout with your `order_id`
2. Store the `order_id` in your system
3. Use this endpoint to check status anytime
4. Poll periodically or use webhooks for updates

## Error Handling

- **404**: Order ID not found or doesn't belong to you
- **500**: Server error (check logs)
- **401**: Invalid or expired token (login again)

## Best Practices

1. Store your `order_id` when creating payouts
2. Use this endpoint for status checks instead of storing our `txn_id`
3. Implement retry logic for network failures
4. Cache successful responses to reduce API calls
5. Handle null UTR values (not available until SUCCESS)
