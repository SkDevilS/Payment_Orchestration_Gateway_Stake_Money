# Payout Callback URL Implementation Summary

## Overview
Successfully implemented optional transaction-specific callback URL parameter for direct payout transactions. Merchants can now provide a unique callback URL for each payout, which will receive status updates when the payout completes.

## What Was Implemented

### 1. Database Changes
- Added `callback_url` column to `payout_transactions` table (VARCHAR 500, nullable)
- Added index on `callback_url` for performance
- Migration scripts created:
  - `add_callback_url_to_payout.py` (Python migration)
  - `add_callback_url_to_payout.sql` (SQL migration)

### 2. API Changes
- Updated `POST /api/payout/client/direct-payout` endpoint
- Added optional `callback_url` parameter
- Parameter is completely optional - if not provided, system falls back to merchant-level callback

### 3. Callback Forwarding Logic
Created centralized callback forwarding utility (`callback_forwarder.py`) with:
- `forward_payout_callback()` - Handles HTTP POST to callback URL
- `get_transaction_callback_url()` - Retrieves callback URL for a transaction
- Automatic logging of all callback attempts (success and failure)
- 10-second timeout for callback requests
- Error handling and retry logging

### 4. Updated Callback Handlers
All payout callback handlers now support transaction-specific callback URLs:

#### PayTouch2 (`paytouch2_callback_routes.py`)
- Checks transaction-specific `callback_url` first
- Falls back to merchant-level `payout_callback_url`
- Uses centralized `forward_payout_callback()` utility

#### PayTouch (`paytouch_callback_routes.py`)
- Checks transaction-specific `callback_url` first
- Falls back to merchant-level `payout_callback_url`
- Uses centralized `forward_payout_callback()` utility

#### Mudrape (`mudrape_callback_routes.py`)
- Checks transaction-specific `callback_url` first
- Falls back to merchant-level `callback_url`
- Uses centralized `forward_payout_callback()` utility

#### PayU (`payu_webhook_routes.py`)
- Updated `send_merchant_callback()` function
- Checks transaction-specific `callback_url` first
- Falls back to merchant-level `payout_callback_url`
- Uses centralized `forward_payout_callback()` utility

## Callback Priority Order

For each payout transaction, the system checks for callback URLs in this order:

1. **Transaction-specific callback URL** (from `payout_transactions.callback_url`)
   - Provided in the payout request
   - Highest priority
   
2. **Merchant-level callback URL** (from `merchant_callbacks.payout_callback_url`)
   - Configured at merchant level
   - Used if no transaction-specific URL provided
   
3. **No callback** (if neither is configured)
   - Transaction status is updated normally
   - No callback is sent

## Files Created

1. `backend/add_callback_url_to_payout.py` - Database migration script
2. `backend/add_callback_url_to_payout.sql` - SQL migration script
3. `backend/callback_forwarder.py` - Centralized callback forwarding utility
4. `backend/PAYOUT_CALLBACK_URL_FEATURE.md` - Feature documentation
5. `backend/test_payout_callback_url.py` - Test script
6. `backend/PAYOUT_CALLBACK_URL_IMPLEMENTATION_SUMMARY.md` - This file

## Files Modified

1. `backend/payout_routes.py`
   - Added `callback_url` parameter extraction
   - Updated INSERT statement to include `callback_url`

2. `backend/paytouch2_callback_routes.py`
   - Updated `handle_paytouch2_payout_callback()` function
   - Replaced inline callback logic with centralized utility

3. `backend/paytouch_callback_routes.py`
   - Updated `paytouch_payout_callback()` function
   - Replaced inline callback logic with centralized utility

4. `backend/mudrape_callback_routes.py`
   - Updated `mudrape_payout_callback()` function
   - Replaced inline callback logic with centralized utility

5. `backend/payu_webhook_routes.py`
   - Updated `send_merchant_callback()` function
   - Replaced inline callback logic with centralized utility

## How It Works

### Step 1: Merchant Initiates Payout
```json
POST /api/payout/client/direct-payout
{
  "amount": 1000,
  "tpin": "1234",
  "account_holder_name": "John Doe",
  "account_number": "1234567890",
  "ifsc_code": "SBIN0001234",
  "bank_name": "State Bank of India",
  "order_id": "ORDER123",
  "callback_url": "https://merchant.com/payout-webhook"  // OPTIONAL
}
```

### Step 2: System Stores Callback URL
- Callback URL is stored in `payout_transactions.callback_url`
- Payout is processed through payment gateway

### Step 3: Payment Gateway Sends Callback
- Payment gateway (PayTouch2, PayTouch, Mudrape, or PayU) sends status update
- System receives callback and updates transaction status

### Step 4: System Forwards Callback to Merchant
- System checks for transaction-specific callback URL
- If not found, checks for merchant-level callback URL
- If found, forwards callback with standardized payload:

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

### Step 5: Callback Logging
- All callback attempts are logged in `callback_logs` table
- Includes request data, response code, and response data
- Useful for debugging and monitoring

## Benefits

1. **Flexibility**: Different payouts can have different callback URLs
2. **Integration**: Easier integration with multiple systems
3. **Backward Compatible**: Existing merchants continue to work without changes
4. **Centralized Logic**: Single utility function for all callback forwarding
5. **Logging**: Complete audit trail of all callback attempts
6. **Error Handling**: Robust error handling and timeout management

## Testing

### Manual Testing
1. Run database migration:
   ```bash
   python3 backend/add_callback_url_to_payout.py
   ```

2. Test with callback URL:
   ```bash
   # Use webhook.site to generate a test URL
   curl -X POST http://localhost:5000/api/payout/client/direct-payout \
     -H "Authorization: Bearer YOUR_JWT_TOKEN" \
     -H "Content-Type: application/json" \
     -d '{
       "amount": 100,
       "tpin": "1234",
       "account_holder_name": "Test User",
       "account_number": "1234567890",
       "ifsc_code": "SBIN0001234",
       "bank_name": "State Bank of India",
       "order_id": "TEST123",
       "callback_url": "https://webhook.site/YOUR-UNIQUE-ID"
     }'
   ```

3. Test without callback URL:
   ```bash
   # Should use merchant-level callback URL
   curl -X POST http://localhost:5000/api/payout/client/direct-payout \
     -H "Authorization: Bearer YOUR_JWT_TOKEN" \
     -H "Content-Type: application/json" \
     -d '{
       "amount": 100,
       "tpin": "1234",
       "account_holder_name": "Test User",
       "account_number": "1234567890",
       "ifsc_code": "SBIN0001234",
       "bank_name": "State Bank of India",
       "order_id": "TEST456"
     }'
   ```

### Automated Testing
Run the test script:
```bash
python3 backend/test_payout_callback_url.py
```

## Monitoring

### Check Callback Logs
```sql
-- Recent callback attempts
SELECT 
    txn_id,
    callback_url,
    response_code,
    LEFT(request_data, 100) as request_preview,
    LEFT(response_data, 100) as response_preview,
    created_at
FROM callback_logs
WHERE merchant_id = 'YOUR_MERCHANT_ID'
ORDER BY created_at DESC
LIMIT 10;

-- Failed callbacks
SELECT 
    txn_id,
    callback_url,
    response_code,
    response_data,
    created_at
FROM callback_logs
WHERE merchant_id = 'YOUR_MERCHANT_ID'
AND response_code != 200
ORDER BY created_at DESC;
```

### Check Transaction Callback URLs
```sql
-- Transactions with callback URLs
SELECT 
    txn_id,
    order_id,
    callback_url,
    status,
    created_at
FROM payout_transactions
WHERE callback_url IS NOT NULL
ORDER BY created_at DESC
LIMIT 10;
```

## Security Considerations

1. **HTTPS Recommended**: Callback URLs should use HTTPS
2. **Timeout**: 10-second timeout prevents hanging requests
3. **Validation**: Merchants should validate callbacks using txn_id and reference_id
4. **Logging**: All attempts are logged for audit purposes
5. **Error Handling**: Failed callbacks don't affect transaction processing

## Future Enhancements

Potential improvements for future versions:

1. **Retry Logic**: Automatic retry for failed callbacks
2. **Signature Verification**: Add HMAC signature for callback authentication
3. **Callback Queue**: Use message queue for reliable delivery
4. **Rate Limiting**: Prevent callback flooding
5. **Custom Headers**: Allow merchants to specify custom headers
6. **Webhook Management UI**: Admin panel for managing webhooks

## Deployment Checklist

- [x] Database migration scripts created
- [x] API endpoint updated
- [x] Callback handlers updated (PayTouch2, PayTouch, Mudrape, PayU)
- [x] Centralized callback utility created
- [x] Documentation created
- [x] Test scripts created
- [ ] Run database migration on production
- [ ] Test with real payment gateways
- [ ] Monitor callback logs
- [ ] Update API documentation for merchants

## Support

For issues or questions:
1. Check callback logs in database
2. Review transaction status in `payout_transactions`
3. Verify callback URL is accessible
4. Check server logs for error messages

## Conclusion

The payout callback URL feature is now fully implemented and ready for testing. All major payment gateways (PayTouch2, PayTouch, Mudrape, PayU) support transaction-specific callback URLs with automatic fallback to merchant-level callbacks.
