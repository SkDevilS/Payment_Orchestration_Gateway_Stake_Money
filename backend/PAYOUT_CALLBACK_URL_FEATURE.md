# Payout Callback URL Feature

## Overview
This feature allows merchants to provide a transaction-specific callback URL when initiating a direct payout. When the payout status is updated (SUCCESS/FAILED), the system will forward the callback to the provided URL.

## Key Features
- **Optional Parameter**: The `callback_url` parameter is completely optional
- **Transaction-Specific**: Each payout can have its own callback URL
- **Fallback Support**: If no transaction-specific callback URL is provided, the system falls back to merchant-level callback URL (if configured)
- **Automatic Forwarding**: Callbacks are automatically forwarded when payout status changes
- **Logging**: All callback attempts are logged in the `callback_logs` table

## API Changes

### Direct Payout Endpoint
**Endpoint**: `POST /api/payout/client/direct-payout`

**New Optional Parameter**:
```json
{
  "amount": 1000,
  "tpin": "1234",
  "account_holder_name": "John Doe",
  "account_number": "1234567890",
  "ifsc_code": "SBIN0001234",
  "bank_name": "State Bank of India",
  "order_id": "ORDER123456",
  "callback_url": "https://merchant.com/payout-callback"  // NEW: Optional
}
```

### Callback URL Behavior

1. **If `callback_url` is provided**: 
   - The callback will be sent to this URL when payout status changes
   - This takes priority over merchant-level callback URL

2. **If `callback_url` is NOT provided**:
   - System checks for merchant-level callback URL in `merchant_callbacks` table
   - If found, callback is sent to merchant-level URL
   - If not found, no callback is sent (normal status update only)

## Callback Payload

When a payout status changes, the following payload is sent to the callback URL:

```json
{
  "txn_id": "TXNABC123",
  "reference_id": "DP20260330123456ABC",
  "status": "SUCCESS",
  "utr": "123456789012",
  "pg_txn_id": "PG_TXN_123",
  "pg_partner": "Paytouch2",
  "amount": 1000,
  "timestamp": "2026-03-30T12:34:56.789"
}
```

### Status Values
- `SUCCESS`: Payout completed successfully
- `FAILED`: Payout failed
- `QUEUED`: Payout is queued for processing
- `INPROCESS`: Payout is being processed
- `INITIATED`: Payout has been initiated

## Database Changes

### New Column in `payout_transactions` Table
```sql
ALTER TABLE payout_transactions
ADD COLUMN callback_url VARCHAR(500) NULL AFTER purpose;

ALTER TABLE payout_transactions
ADD INDEX idx_callback_url (callback_url);
```

## Implementation Details

### Files Modified
1. **backend/payout_routes.py**
   - Added `callback_url` parameter to `client_direct_payout` function
   - Updated INSERT statement to include `callback_url`

2. **backend/callback_forwarder.py** (NEW)
   - Utility module for forwarding callbacks
   - Handles HTTP requests and logging

3. **backend/paytouch2_callback_routes.py**
   - Updated to check transaction-specific callback URL first
   - Falls back to merchant-level callback URL

4. **backend/paytouch_callback_routes.py**
   - Updated to check transaction-specific callback URL first
   - Falls back to merchant-level callback URL

5. **backend/mudrape_callback_routes.py**
   - Updated to check transaction-specific callback URL first
   - Falls back to merchant-level callback URL

### Callback Priority
1. Transaction-specific `callback_url` (from payout request)
2. Merchant-level `payout_callback_url` (from merchant_callbacks table)
3. No callback (if neither is configured)

## Usage Examples

### Example 1: With Callback URL
```bash
curl -X POST https://api.example.com/api/payout/client/direct-payout \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "amount": 5000,
    "tpin": "1234",
    "account_holder_name": "Jane Smith",
    "account_number": "9876543210",
    "ifsc_code": "HDFC0001234",
    "bank_name": "HDFC Bank",
    "order_id": "ORD789",
    "callback_url": "https://myapp.com/webhooks/payout"
  }'
```

### Example 2: Without Callback URL (Uses Merchant-Level Callback)
```bash
curl -X POST https://api.example.com/api/payout/client/direct-payout \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "amount": 5000,
    "tpin": "1234",
    "account_holder_name": "Jane Smith",
    "account_number": "9876543210",
    "ifsc_code": "HDFC0001234",
    "bank_name": "HDFC Bank",
    "order_id": "ORD789"
  }'
```

## Security Considerations

1. **HTTPS Only**: Callback URLs should use HTTPS for security
2. **Timeout**: Callback requests timeout after 10 seconds
3. **Retry**: Currently no automatic retry (logged for manual review)
4. **Validation**: Merchants should validate callback authenticity using txn_id and reference_id

## Monitoring

All callback attempts are logged in the `callback_logs` table:
- Successful callbacks (with response code and data)
- Failed callbacks (with error message)
- Timeout errors

Query callback logs:
```sql
SELECT * FROM callback_logs 
WHERE merchant_id = 'YOUR_MERCHANT_ID' 
ORDER BY created_at DESC 
LIMIT 10;
```

## Migration

To apply the database changes:

```bash
# Using Python script
python3 backend/add_callback_url_to_payout.py

# Or using SQL directly
mysql -u username -p database_name < backend/add_callback_url_to_payout.sql
```

## Testing

1. Create a test payout with callback URL
2. Monitor the callback logs
3. Verify callback is received at the provided URL
4. Check that status updates work correctly

## Notes

- The callback URL is stored per transaction, allowing different URLs for different payouts
- If a merchant wants all payouts to use the same callback URL, they should configure it at the merchant level instead
- Transaction-specific callbacks are useful for integrations where different systems handle different payouts
