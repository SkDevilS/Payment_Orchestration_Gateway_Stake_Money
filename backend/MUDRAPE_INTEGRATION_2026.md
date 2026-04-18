# Mudrape Payment Gateway Integration - 2026 Update

## Overview
This document describes the updated Mudrape payin integration based on the new API specifications provided by the Mudrape team in 2026.

## What Changed?

### Old API (Before 2026)
- Used token-based authentication with `/api/api-mudrape/genrate-token`
- Created orders with `/api/api-payment/create-order`
- Checked status with GET `/api/api-mudrape/status?txnId=...`
- Required merchant MID, email, and secret key

### New API (2026)
- Uses header-based authentication (x-user-id, x-api-key, x-api-secret)
- Creates payment intents with `/api/mudrape-payin/create-intent`
- Checks status with POST `/api/mudrape-payin/status-check`
- Simplified authentication - no token generation needed
- Real-time webhooks for payment status updates

## API Endpoints

### Base URL
```
https://agentmudrape.com
```

### Authentication Headers
All API requests must include these headers:
```
x-user-id: YOUR_USER_ID
x-api-key: YOUR_API_KEY
x-api-secret: YOUR_API_SECRET
Content-Type: application/json
```

### 1. Create Payment Intent

**Endpoint:** `POST /api/mudrape-payin/create-intent`

**Request:**
```json
{
  "orderId": "ORDER123456",
  "amount": 100.50,
  "customerName": "John Doe",
  "customerPhone": "9876543210",
  "paymentRemark": "Payment for Order #123456"
}
```

**Response (Success):**
```json
{
  "success": true,
  "message": "Intent created successfully",
  "data": {
    "payinId": "clx1234567890abcdef",
    "payinReferenceId": "PAYIN_1712345678_A1B2C3D4",
    "orderId": "ORDER123456",
    "transactionId": "TXN_IND_1712345678",
    "amount": 100.50,
    "status": "PENDING",
    "intentLink": "upi://pay?pa=merchant@upi&pn=MerchantName&am=100.50&tr=TXN123",
    "merchantReferenceId": "MREF_123456",
    "channel": "INDICONNECT",
    "createdAt": "2026-04-11T10:30:00.000Z"
  }
}
```

**Key Fields:**
- `payinReferenceId`: Use this for status checks
- `intentLink`: UPI deep link to show to customer
- `transactionId`: Provider's transaction ID

### 2. Check Payment Status

**Endpoint:** `POST /api/mudrape-payin/status-check`

**Request (using any identifier):**
```json
{
  "orderId": "ORDER123456"
}
```
OR
```json
{
  "payinReferenceId": "PAYIN_1712345678_A1B2C3D4"
}
```
OR
```json
{
  "transactionId": "TXN_IND_1712345678"
}
```

**Response (Success):**
```json
{
  "success": true,
  "message": "Status checked successfully",
  "data": {
    "payinId": "clx1234567890abcdef",
    "payinReferenceId": "PAYIN_1712345678_A1B2C3D4",
    "orderId": "ORDER123456",
    "transactionId": "TXN_IND_1712345678",
    "amount": 100.50,
    "status": "SUCCESS",
    "channel": "INDICONNECT",
    "bankTransactionId": "312345678901",
    "bankReferenceNumber": "BNK123456789",
    "transactedAt": "2026-04-11T10:35:00.000Z",
    "createdAt": "2026-04-11T10:30:00.000Z",
    "updatedAt": "2026-04-11T10:35:00.000Z"
  }
}
```

**Status Values:**
- `PENDING`: Payment initiated, waiting for customer
- `SUCCESS`: Payment completed successfully
- `FAILED`: Payment failed

### 3. Webhook (Callback)

Mudrape sends real-time payment status updates to your webhook URL.

**Your Webhook URL:**
```
https://admin.moneyone.co.in/api/callback/mudrape/payin
```

**Webhook Payload:**
```json
{
  "payinId": "clx1234567890abcdef",
  "orderId": "ORDER123456",
  "externalTxnId": "TXN_IND_1712345678",
  "amount": 100.50,
  "status": "SUCCESS",
  "bankTransactionId": "312345678901",
  "bankReferenceNumber": "BNK123456789",
  "channel": "INDICONNECT",
  "customerName": "John Doe",
  "timestamp": "2026-04-11T10:35:00.000Z",
  "provider": "INDICONNECT"
}
```

**Your webhook must:**
- Return HTTP 200 on successful receipt
- Process the webhook asynchronously if needed
- Be publicly accessible via HTTPS

## Configuration

### Environment Variables (.env)

Add these to your `backend/.env` file:

```bash
# Mudrape Configuration (Updated 2026)
MUDRAPE_BASE_URL=https://agentmudrape.com
MUDRAPE_USER_ID=YOUR_USER_ID_HERE
MUDRAPE_API_KEY=YOUR_API_KEY_HERE
MUDRAPE_API_SECRET=YOUR_API_SECRET_HERE
```

**Get these credentials from the Mudrape team.**

## Implementation Files

### 1. Service Layer
**File:** `backend/mudrape_service.py`
- Handles API communication with Mudrape
- Creates payment intents
- Checks payment status
- Auto-checks status after 60 seconds (fallback if webhook fails)

### 2. Callback Handler
**File:** `backend/mudrape_callback_routes.py`
- Receives webhooks from Mudrape
- Updates transaction status
- Credits merchant and admin wallets
- Forwards callbacks to merchant (if configured)

### 3. Configuration
**File:** `backend/config.py`
- Loads Mudrape credentials from environment variables

## Callback URL for Mudrape Team

**Provide this URL to the Mudrape team for webhook configuration:**

```
https://admin.moneyone.co.in/api/callback/mudrape/payin
```

OR if using a different domain:

```
https://YOUR_BACKEND_DOMAIN/api/callback/mudrape/payin
```

**Requirements:**
- Must be HTTPS (not HTTP)
- Must be publicly accessible
- Must return HTTP 200 on successful receipt

## Testing

### Test Webhook Endpoint
```bash
curl https://admin.moneyone.co.in/api/callback/mudrape/test
```

Expected response:
```json
{
  "success": true,
  "message": "Mudrape webhook endpoint is active",
  "timestamp": "2026-04-18T..."
}
```

### Test Create Intent
Use your merchant dashboard or API to create a test payment.

### Test Status Check
The system automatically checks status after 60 seconds if webhook doesn't arrive.

## Payment Flow

1. **Merchant creates payment:**
   - Calls `/api/payin/order/create` with encrypted data
   - System routes to Mudrape based on service routing
   - Mudrape service calls `/api/mudrape-payin/create-intent`

2. **Customer pays:**
   - Customer scans QR or clicks UPI link
   - Completes payment in their UPI app

3. **Status update (two methods):**
   - **Method A (Webhook):** Mudrape sends webhook to your callback URL
   - **Method B (Auto-check):** System checks status after 60 seconds

4. **Wallet credit:**
   - Merchant unsettled wallet credited with net amount
   - Admin unsettled wallet credited with charge amount

## Error Handling

### Common Errors

**400 Bad Request:**
- Missing required fields
- Invalid amount
- Duplicate order ID

**401 Unauthorized:**
- Invalid API credentials
- Check x-user-id, x-api-key, x-api-secret headers

**404 Not Found:**
- Transaction not found in status check
- Payment may not be initiated yet

**503 Service Unavailable:**
- Mudrape service temporarily down
- Retry after some time

## Database Schema

The `payin_transactions` table stores:
- `txn_id`: Internal transaction ID
- `order_id`: Stores `payinReferenceId` from Mudrape
- `pg_txn_id`: Stores `transactionId` from Mudrape
- `bank_ref_no`: Stores `bankReferenceNumber` (UTR)
- `status`: INITIATED, SUCCESS, FAILED
- `pg_partner`: 'MUDRAPE'

## Migration Notes

If you have existing Mudrape transactions:
- Old transactions will continue to work
- New transactions use the new API
- Both APIs can coexist during transition
- Update credentials in .env file
- Provide new webhook URL to Mudrape team

## Support

For issues with:
- **API credentials:** Contact Mudrape team
- **Webhook not receiving:** Check firewall, verify URL with Mudrape team
- **Status not updating:** Check logs in backend console
- **Integration issues:** Check backend logs for detailed error messages

## Checklist

- [ ] Get credentials from Mudrape team (user_id, api_key, api_secret)
- [ ] Update backend/.env file with new credentials
- [ ] Provide webhook URL to Mudrape team: `https://admin.moneyone.co.in/api/callback/mudrape/payin`
- [ ] Test webhook endpoint accessibility
- [ ] Create test payment
- [ ] Verify webhook receives callbacks
- [ ] Verify wallet credits correctly
- [ ] Monitor logs for any errors

## Logs

Check backend logs for:
```
[Mudrape Webhook] Received callback
[Mudrape Webhook] ✓ Transaction updated to SUCCESS
[Auto Status Check] Checking status for...
```

All Mudrape-related logs are prefixed with `[Mudrape Webhook]` or `[Auto Status Check]`.
