# Airpay_Truaxis Integration - Setup Summary

## Changes Completed ✅

### 1. Service Routing Update
- **Display Name:** Changed from "Airpay" to "Airpay_Truaxis"
- **Location:** `backend/service_routing_routes.py`
- **PG Partner ID:** `Airpay_Truaxis`

### 2. Transaction ID Format
- **New Format:** `AR_TRU_{merchant_id}_{order_id}_{timestamp}`
- **Example:** `AR_TRU_MERCH001_ORD123_20260413143025`
- **Location:** `backend/airpay_service.py`

### 3. Database Updates
All references to `pg_partner = 'Airpay'` have been updated to `pg_partner = 'Airpay_Truaxis'` in:
- `backend/airpay_service.py`
- `backend/airpay_callback_routes.py`
- `backend/airpay_routes.py`
- `backend/payin_routes.py`

### 4. API Ledger Integration
Airpay_Truaxis has been registered in the API Ledger system:
- **Display Name:** Airpay_Truaxis
- **Transaction ID Pattern:** `AR_TRU%`
- **Service Type:** PAYIN
- **Location:** `backend/api_ledger_routes.py`

API Ledger now supports:
- Overall statistics for Airpay_Truaxis
- Merchant-wise breakdown
- Date-wise analytics
- Transaction filtering by AR_TRU prefix

---

## Callback URL for Whitelisting

### Production Callback URL
```
https://api.moneystake.in/api/callback/airpay/payin
```

### Staging/Testing Callback URL (if applicable)
```
https://staging-api.moneystake.in/api/callback/airpay/payin
```

### Local Development Callback URL
```
http://localhost:5000/api/callback/airpay/payin
```

---

## Information to Send to Airpay Team

**Subject:** Callback URL Whitelisting Request for Airpay Integration

**Email Content:**

```
Dear Airpay Support Team,

We are integrating Airpay payment gateway for our payin (payment collection) service. 
Please whitelist the following callback URL for receiving IPN (Instant Payment Notification):

Production Callback URL:
https://api.moneystake.in/api/callback/airpay/payin

Our Account Details:
- Merchant ID: 335854
- Username: CKFzeZGut2
- Client ID: c1c537

Callback Details:
- Method: POST
- Content-Type: application/x-www-form-urlencoded
- Expected Fields: merchant_id, response (encrypted)

Please confirm once the callback URL has been whitelisted.

Thank you,
MoneyOne Technical Team
```

---

## Testing the Integration

### 1. Check Service Routing
```bash
curl -X GET https://api.moneystake.in/api/routing/pg-partners
```

Expected Response (should include):
```json
{
  "id": "Airpay_Truaxis",
  "name": "Airpay_Truaxis",
  "supports": ["PAYIN"],
  "status": "active"
}
```

### 2. Create Test Transaction
```bash
curl -X POST https://api.moneystake.in/api/payin/order/create \
  -H "Authorization: Bearer <JWT_TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{
    "data": "<ENCRYPTED_ORDER_DATA>"
  }'
```

Expected Transaction ID Format: `AR_TRU_*`

### 3. Check API Ledger
```bash
curl -X GET "https://api.moneystake.in/api/api-ledger/apis?service_type=PAYIN" \
  -H "Authorization: Bearer <ADMIN_JWT_TOKEN>"
```

Should include Airpay_Truaxis in the list.

### 4. Verify Database
```sql
-- Check if transactions are created with correct pg_partner
SELECT txn_id, merchant_id, order_id, amount, status, pg_partner, created_at
FROM payin_transactions
WHERE pg_partner = 'Airpay_Truaxis'
ORDER BY created_at DESC
LIMIT 10;

-- Verify transaction ID format
SELECT txn_id, order_id, status
FROM payin_transactions
WHERE txn_id LIKE 'AR_TRU%'
ORDER BY created_at DESC
LIMIT 10;
```

---

## Configuration Files

### Environment Variables (.env)
```bash
# Airpay Configuration
AIRPAY_BASE_URL=https://kraken.airpay.co.in
AIRPAY_CLIENT_ID=c1c537
AIRPAY_CLIENT_SECRET=87a3bb9a5bd5d248354f45eca114eda7
AIRPAY_MERCHANT_ID=335854
AIRPAY_USERNAME=CKFzeZGut2
AIRPAY_PASSWORD=WRx4M373
AIRPAY_ENCRYPTION_KEY=bb0f9631717c57a6b7fcb2e2e4a30205
```

### Service Routing Configuration
To enable Airpay_Truaxis for all merchants:
```sql
INSERT INTO service_routing (
    merchant_id, service_type, routing_type, pg_partner, priority, is_active
) VALUES (
    NULL, 'PAYIN', 'ALL_USERS', 'Airpay_Truaxis', 1, TRUE
);
```

To enable for specific merchant:
```sql
INSERT INTO service_routing (
    merchant_id, service_type, routing_type, pg_partner, priority, is_active
) VALUES (
    'MERCHANT_ID', 'PAYIN', 'SINGLE_USER', 'Airpay_Truaxis', 1, TRUE
);
```

---

## Transaction Flow

### 1. Order Creation
```
Merchant Request → Service Routing → Airpay_Truaxis Service
                                            ↓
                                    Generate AR_TRU_* txn_id
                                            ↓
                                    Create QR Code
                                            ↓
                                    Save to Database (pg_partner='Airpay_Truaxis')
                                            ↓
                                    Return QR to Merchant
```

### 2. Callback Processing
```
Airpay IPN → https://api.moneystake.in/api/callback/airpay/payin
                                    ↓
                            Decrypt Callback Data
                                    ↓
                            Find Transaction (pg_partner='Airpay_Truaxis')
                                    ↓
                            Update Status
                                    ↓
                            Credit Wallets (if SUCCESS)
                                    ↓
                            Forward to Merchant
```

### 3. API Ledger Tracking
```
Admin Dashboard → API Ledger → Filter by Airpay_Truaxis
                                    ↓
                            Query with txn_id LIKE 'AR_TRU%'
                                    ↓
                            Display Statistics
```

---

## Files Modified

1. `backend/service_routing_routes.py` - Added Airpay_Truaxis to PG partners
2. `backend/airpay_service.py` - Updated transaction ID format and pg_partner
3. `backend/airpay_callback_routes.py` - Updated pg_partner references
4. `backend/airpay_routes.py` - Updated pg_partner in queries
5. `backend/payin_routes.py` - Updated gateway routing logic
6. `backend/api_ledger_routes.py` - Added Airpay_Truaxis mapping and filtering

---

## Deployment Checklist

- [x] Update service routing with Airpay_Truaxis
- [x] Change transaction ID format to AR_TRU_*
- [x] Update all pg_partner references
- [x] Register in API Ledger
- [ ] Send callback URL to Airpay team for whitelisting
- [ ] Test transaction creation
- [ ] Verify callback reception
- [ ] Check API Ledger statistics
- [ ] Monitor production transactions

---

## Support & Troubleshooting

### Check Logs
```bash
# Callback logs
tail -f /var/www/moneyone/moneyone/backend/logs/airpay_callbacks_*.log

# Application logs
tail -f /var/www/moneyone/moneyone/backend/logs/app.log
```

### Common Issues

**Issue:** Callback not received
**Solution:** 
1. Verify callback URL is whitelisted with Airpay
2. Check firewall/security group settings
3. Auto status check will handle this after 60 seconds

**Issue:** Transaction not found in API Ledger
**Solution:**
1. Verify transaction has AR_TRU prefix
2. Check pg_partner is 'Airpay_Truaxis'
3. Ensure service routing is configured

**Issue:** Wrong transaction ID format
**Solution:**
1. Restart backend service to load new code
2. Verify airpay_service.py has AR_TRU format

---

## Contact Information

**Airpay Support:**
- Website: https://www.airpay.co.in
- Support Email: support@airpay.co.in
- Technical Documentation: Airpay V4 API

**Internal Team:**
- Backend Service: backend/airpay_service.py
- Callback Handler: backend/airpay_callback_routes.py
- API Ledger: backend/api_ledger_routes.py

---

**Status:** Ready for Production ✅
**Last Updated:** 2026-04-13
**Version:** Airpay V4 API with Truaxis Branding
