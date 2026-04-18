# Payout Status Check by Order ID API

## Overview
This API endpoint allows merchants to check the status of their payout transactions using their own order_id. This is useful for merchants who want to track payouts using their internal order reference system.

## Endpoint Details

### URL
```
GET /api/payout/client/check-status-by-order-id/<order_id>
```

### Authentication
- Requires JWT token (merchant authentication)
- Token must be passed in the Authorization header

### Request

#### Headers
```
Authorization: Bearer <jwt_token>
Content-Type: application/json
```

#### URL Parameters
- `order_id` (string, required): The merchant's order ID used when creating the payout

#### Example Request
```bash
curl -X GET "http://your-domain.com/api/payout/client/check-status-by-order-id/ORD20260403123456ABCD1234" \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
```

### Response

#### Success Response (200 OK)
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

#### Response Fields
| Field | Type | Description |
|-------|------|-------------|
| `txn_id` | string | Our internal transaction ID |
| `order_id` | string | Merchant's order ID (provided during payout creation) |
| `reference_id` | string | Our internal reference ID |
| `status` | string | Current payout status (INITIATED, PENDING, SUCCESS, FAILED, etc.) |
| `utr` | string | Bank UTR number (null if not available yet) |
| `amount` | float | Payout amount |
| `pg_partner` | string | Payment gateway partner used |
| `created_at` | string | Transaction creation timestamp |
| `completed_at` | string | Transaction completion timestamp (null if not completed) |

#### Error Responses

**Transaction Not Found (404)**
```json
{
  "success": false,
  "message": "Transaction not found with the provided order_id or unauthorized"
}
```

**Database Connection Error (500)**
```json
{
  "success": false,
  "message": "Database connection failed"
}
```

**Internal Server Error (500)**
```json
{
  "success": false,
  "message": "Error checking payout status: <error_details>"
}
```

## Status Values

The `status` field can have the following values:

- `INITIATED`: Payout has been created but not yet processed
- `PENDING`: Payout is being processed by the payment gateway
- `SUCCESS`: Payout completed successfully
- `FAILED`: Payout failed
- `REVERSED`: Payout was reversed

## Security Features

1. **Merchant Authorization**: The endpoint ensures that merchants can only check their own transactions
2. **JWT Authentication**: Requires valid JWT token for authentication
3. **SQL Injection Protection**: Uses parameterized queries

## Usage Example (Python)

```python
import requests

# Login to get token
login_response = requests.post(
    "http://your-domain.com/api/auth/login",
    json={"email": "merchant@example.com", "password": "password"}
)
token = login_response.json()['access_token']

# Check payout status
order_id = "ORD20260403123456ABCD1234"
response = requests.get(
    f"http://your-domain.com/api/payout/client/check-status-by-order-id/{order_id}",
    headers={"Authorization": f"Bearer {token}"}
)

if response.status_code == 200:
    data = response.json()['data']
    print(f"Status: {data['status']}")
    print(f"UTR: {data['utr']}")
    print(f"Amount: {data['amount']}")
else:
    print(f"Error: {response.json()['message']}")
```

## Usage Example (JavaScript)

```javascript
// Login to get token
const loginResponse = await fetch('http://your-domain.com/api/auth/login', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    email: 'merchant@example.com',
    password: 'password'
  })
});
const { access_token } = await loginResponse.json();

// Check payout status
const orderId = 'ORD20260403123456ABCD1234';
const response = await fetch(
  `http://your-domain.com/api/payout/client/check-status-by-order-id/${orderId}`,
  {
    headers: { 'Authorization': `Bearer ${access_token}` }
  }
);

const result = await response.json();
if (result.success) {
  console.log('Status:', result.data.status);
  console.log('UTR:', result.data.utr);
  console.log('Amount:', result.data.amount);
} else {
  console.error('Error:', result.message);
}
```

## Testing

Use the provided test script to verify the endpoint:

```bash
# Update the test script with your credentials and order_id
python backend/test_check_payout_by_order_id.py
```

## Notes

1. The `order_id` must be provided by the merchant when creating the payout
2. Each merchant can only access their own transactions
3. The UTR (Unique Transaction Reference) may be null if the payout is still pending
4. The `completed_at` timestamp will be null until the payout is completed
5. This endpoint provides a read-only view of the transaction status

## Related Endpoints

- `POST /api/payout/client/direct-payout` - Create a new payout
- `GET /api/payout/client/check-status/<txn_id>` - Check status using our txn_id
- `GET /api/payout/client/payout-report` - Get payout report with filters
