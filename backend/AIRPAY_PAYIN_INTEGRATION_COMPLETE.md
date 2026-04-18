# Airpay Payin Integration - Complete Setup Guide

## Overview
Airpay has been fully integrated into the MoneyOne payment system for payin (payment collection) operations. This document provides a complete guide for configuration and deployment.

## Integration Status: ✅ COMPLETE

### Components Integrated

1. **Service Layer** (`airpay_service.py`)
   - OAuth2 token generation with caching
   - AES-256-CBC encryption/decryption
   - QR code generation for UPI payments
   - Payment status verification
   - Automatic status checking (60-second fallback)

2. **API Routes** (`airpay_routes.py`)
   - `/api/airpay/order/create` - Create payin orders
   - `/api/airpay/status/<txn_id>` - Check status by transaction ID
   - `/api/airpay/status/order/<order_id>` - Check status by order ID

3. **Callback Handler** (`airpay_callback_routes.py`)
   - `/api/callback/airpay/payin` - IPN (Instant Payment Notification)
   - Encrypted callback decryption
   - Transaction status updates
   - Wallet crediting (merchant + admin)
   - Merchant callback forwarding

4. **Service Routing** (`service_routing_routes.py`)
   - Airpay added to PG partners list
   - Supports PAYIN service type
   - Can be assigned to specific merchants or all users

5. **Main Application** (`app.py`)
   - Blueprints registered: `airpay_bp`, `airpay_callback_bp`

6. **Payin Routes** (`payin_routes.py`)
   - Airpay integrated in gateway routing logic
   - Status check implementation included

## Configuration

### Environment Variables (.env)

The following Airpay configuration is already present in `.env`:

```bash
# Airpay Configuration
AIRPAY_BASE_URL=https://kraken.airpay.co.in
AIRPAY_CLIENT_ID=c1c537
AIRPAY_CLIENT_SECRET=87a3bb9a5bd5d248354f45eca114eda7
AIRPAY_MERCHANT_ID=335854
AIRPAY_USERNAME=CKFzeZGut2
AIRPAY_PASSWORD=WRx4M373
# Airpay encryption key is generated from: MD5(username~:~password)
# Do not change this manually - it's auto-generated in code
AIRPAY_ENCRYPTION_KEY=bb0f9631717c57a6b7fcb2e2e4a30205
```

### Config.py

Configuration is already set up in `backend/config.py`:

```python
# Airpay Configuration
AIRPAY_BASE_URL = os.getenv('AIRPAY_BASE_URL', 'https://kraken.airpay.co.in')
AIRPAY_CLIENT_ID = os.getenv('AIRPAY_CLIENT_ID', '')
AIRPAY_CLIENT_SECRET = os.getenv('AIRPAY_CLIENT_SECRET', '')
AIRPAY_MERCHANT_ID = os.getenv('AIRPAY_MERCHANT_ID', '')
AIRPAY_USERNAME = os.getenv('AIRPAY_USERNAME', '')
AIRPAY_PASSWORD = os.getenv('AIRPAY_PASSWORD', '')
AIRPAY_ENCRYPTION_KEY = os.getenv('AIRPAY_ENCRYPTION_KEY', '')
AIRPAY_SECRET = os.getenv('AIRPAY_SECRET', os.getenv('AIRPAY_CLIENT_SECRET', ''))
```

## Production Deployment Steps

### Step 1: Update Production Environment Variables

Add the following to your production `.env` file with **production credentials**:

```bash
# Airpay Production Configuration
AIRPAY_BASE_URL=https://kraken.airpay.co.in
AIRPAY_CLIENT_ID=<YOUR_PRODUCTION_CLIENT_ID>
AIRPAY_CLIENT_SECRET=<YOUR_PRODUCTION_CLIENT_SECRET>
AIRPAY_MERCHANT_ID=<YOUR_PRODUCTION_MERCHANT_ID>
AIRPAY_USERNAME=<YOUR_PRODUCTION_USERNAME>
AIRPAY_PASSWORD=<YOUR_PRODUCTION_PASSWORD>
AIRPAY_ENCRYPTION_KEY=<AUTO_GENERATED_FROM_USERNAME_PASSWORD>
AIRPAY_SECRET=<YOUR_PRODUCTION_SECRET>
```

**Note:** The `AIRPAY_ENCRYPTION_KEY` is automatically generated in the code using:
```
MD5(username~:~password)
```

### Step 2: Verify Database Tables

Ensure the following tables exist:

1. **payin_transactions** - Stores payin transaction records
2. **merchant_wallet_transactions** - Tracks wallet credits
3. **service_routing** - Manages gateway routing
4. **callback_logs** - Logs callback attempts

### Step 3: Configure Service Routing

#### Option A: Via Admin Dashboard

1. Login to admin dashboard
2. Navigate to **Service Routing** section
3. Click **Add New Route**
4. Configure:
   - **Service Type:** PAYIN
   - **PG Partner:** Airpay
   - **Routing Type:** 
     - `ALL_USERS` - Apply to all merchants
     - `SINGLE_USER` - Apply to specific merchant
   - **Merchant:** (if SINGLE_USER selected)
   - **Priority:** 1
   - **Status:** Active

#### Option B: Via Database

```sql
-- For all users
INSERT INTO service_routing (
    merchant_id, service_type, routing_type, pg_partner, priority, is_active
) VALUES (
    NULL, 'PAYIN', 'ALL_USERS', 'Airpay', 1, TRUE
);

-- For specific merchant
INSERT INTO service_routing (
    merchant_id, service_type, routing_type, pg_partner, priority, is_active
) VALUES (
    'MERCHANT_ID_HERE', 'PAYIN', 'SINGLE_USER', 'Airpay', 1, TRUE
);
```

### Step 4: Whitelist Callback URL with Airpay

Contact Airpay support to whitelist your callback URL:

```
Production: https://api.moneystake.in/api/callback/airpay/payin
Staging: https://staging-api.moneystake.in/api/callback/airpay/payin
```

### Step 5: Restart Backend Service

```bash
cd /var/www/moneyone/moneyone/backend
sudo systemctl restart moneyone-backend
# or
sudo supervisorctl restart moneyone-backend
```

### Step 6: Verify Integration

#### Test Payin Order Creation

```bash
curl -X POST https://api.moneystake.in/api/payin/order/create \
  -H "Authorization: Bearer <JWT_TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{
    "data": "<ENCRYPTED_ORDER_DATA>"
  }'
```

Expected Response:
```json
{
  "success": true,
  "message": "Order created successfully",
  "data": "<ENCRYPTED_RESPONSE_WITH_QR_CODE>"
}
```

#### Check Service Routing

```bash
curl -X GET https://api.moneystake.in/api/routing/pg-partners
```

Should include:
```json
{
  "id": "Airpay",
  "name": "Airpay",
  "supports": ["PAYIN"],
  "status": "active"
}
```

## Features

### ✅ Implemented Features

1. **UPI QR Code Generation**
   - Dynamic QR code for each transaction
   - UPI link support
   - Automatic expiry handling

2. **Encrypted Communication**
   - AES-256-CBC encryption for requests
   - Secure callback decryption
   - Checksum validation

3. **OAuth2 Token Management**
   - Automatic token generation
   - Token caching with expiry
   - Auto-refresh on expiry

4. **Payment Status Verification**
   - Real-time status checks
   - Order ID and transaction ID lookup
   - RRN/UTR tracking

5. **Wallet Management**
   - Automatic merchant wallet crediting
   - Admin commission tracking
   - Idempotent wallet operations

6. **Callback Handling**
   - IPN callback processing
   - Merchant callback forwarding
   - Comprehensive logging

7. **Auto Status Check**
   - 60-second fallback mechanism
   - Handles callback failures
   - Background thread processing

## API Endpoints

### Merchant APIs (JWT Required)

#### 1. Create Payin Order
```
POST /api/payin/order/create
Authorization: Bearer <JWT_TOKEN>
Content-Type: application/json

Body:
{
  "data": "<ENCRYPTED_ORDER_DATA>"
}

Encrypted Data Structure:
{
  "amount": 100.00,
  "orderid": "ORDER123",
  "payee_fname": "John",
  "payee_lname": "Doe",
  "payee_mobile": "9876543210",
  "payee_email": "john@example.com",
  "productinfo": "Product Description",
  "callbackurl": "https://merchant.com/callback"
}
```

#### 2. Check Status by Transaction ID
```
GET /api/payin/status/<txn_id>
Authorization: Bearer <JWT_TOKEN>
```

#### 3. Check Status by Order ID
```
GET /api/payin/status/order/<order_id>
Authorization: Bearer <JWT_TOKEN>
```

### Callback Endpoint (Public)

#### Airpay IPN Callback
```
POST /api/callback/airpay/payin
Content-Type: application/x-www-form-urlencoded

Body:
merchant_id=<MERCHANT_ID>
response=<ENCRYPTED_CALLBACK_DATA>
```

## Transaction Flow

### 1. Order Creation Flow
```
Merchant → API → Service Routing → Airpay Service
                                    ↓
                              OAuth2 Token
                                    ↓
                              Encrypt Order Data
                                    ↓
                              Generate QR Code
                                    ↓
                              Save to Database
                                    ↓
                              Schedule Auto Check (60s)
                                    ↓
                              Return QR to Merchant
```

### 2. Payment Callback Flow
```
Airpay IPN → Callback Handler → Decrypt Data
                                    ↓
                              Find Transaction
                                    ↓
                              Update Status
                                    ↓
                              Credit Wallets (if SUCCESS)
                                    ↓
                              Forward to Merchant
                                    ↓
                              Log Callback
```

### 3. Status Check Flow
```
Merchant/Auto Check → Airpay Service → Verify Payment API
                                            ↓
                                      Decrypt Response
                                            ↓
                                      Update Transaction
                                            ↓
                                      Credit Wallets (if SUCCESS)
                                            ↓
                                      Return Status
```

## Status Mapping

| Airpay Status Code | Our Status | Description |
|-------------------|-----------|-------------|
| 200 | SUCCESS | Transaction successful |
| 211 | PROCESSING | Transaction processing |
| 400 | FAILED | Transaction failed |
| 401 | FAILED | Not registered properly |
| 402 | FAILED | Not yet processed |
| 403 | FAILED | No callback from bank |
| 405 | FAILED | Transaction bounced |
| 503 | NOT_FOUND | No records found |
| Others | INITIATED | Default status |

## Monitoring & Logs

### Log Files
```
/var/www/moneyone/moneyone/backend/logs/airpay_callbacks_YYYYMMDD.log
```

### Database Monitoring

```sql
-- Check recent Airpay transactions
SELECT txn_id, order_id, amount, status, created_at, completed_at
FROM payin_transactions
WHERE pg_partner = 'Airpay'
ORDER BY created_at DESC
LIMIT 20;

-- Check callback logs
SELECT merchant_id, txn_id, callback_url, response_code, created_at
FROM callback_logs
WHERE txn_id IN (
    SELECT txn_id FROM payin_transactions WHERE pg_partner = 'Airpay'
)
ORDER BY created_at DESC
LIMIT 20;

-- Check wallet credits
SELECT merchant_id, amount, txn_type, description, created_at
FROM merchant_wallet_transactions
WHERE reference_id IN (
    SELECT txn_id FROM payin_transactions WHERE pg_partner = 'Airpay'
)
ORDER BY created_at DESC
LIMIT 20;
```

## Troubleshooting

### Issue: Token Generation Fails
**Solution:** Verify credentials in `.env` file and check Airpay API status

### Issue: Callback Not Received
**Solution:** 
1. Check if callback URL is whitelisted with Airpay
2. Verify firewall/security group allows incoming requests
3. Check callback logs in database
4. Auto status check will handle this after 60 seconds

### Issue: Decryption Fails
**Solution:** 
1. Verify `AIRPAY_ENCRYPTION_KEY` matches MD5(username~:~password)
2. Check if username/password are correct
3. Review encryption key generation in service

### Issue: Wallet Not Credited
**Solution:**
1. Check if transaction status is SUCCESS
2. Verify wallet_service is working
3. Check for duplicate wallet credits (idempotency)
4. Review merchant_wallet_transactions table

## Security Considerations

1. **Encryption Keys:** Never commit production keys to version control
2. **Callback Validation:** All callbacks are decrypted and validated
3. **Idempotency:** Wallet credits are idempotent (no double crediting)
4. **Token Security:** OAuth2 tokens are cached securely in memory
5. **HTTPS Only:** All API calls use HTTPS
6. **Checksum Validation:** All requests include SHA-256 checksums

## Testing

### Test Credentials (Already in .env)
```
AIRPAY_CLIENT_ID=c1c537
AIRPAY_CLIENT_SECRET=87a3bb9a5bd5d248354f45eca114eda7
AIRPAY_MERCHANT_ID=335854
AIRPAY_USERNAME=CKFzeZGut2
AIRPAY_PASSWORD=WRx4M373
```

### Test Scripts Available
- `backend/test_airpay_integration.py` - Full integration test
- `backend/test_airpay_direct.py` - Direct API test
- `backend/check_airpay_simple.py` - Simple connectivity test

## Support

For Airpay-related issues:
- **Airpay Support:** Contact Airpay technical support
- **Documentation:** Refer to Airpay V4 API documentation
- **Internal:** Check logs and database for transaction details

## Changelog

### 2026-04-13
- ✅ Airpay service implementation complete
- ✅ Callback handler implemented
- ✅ Service routing integration added
- ✅ Configuration verified
- ✅ Documentation created

---

**Status:** Production Ready ✅
**Last Updated:** 2026-04-13
**Integration Version:** V4 API
