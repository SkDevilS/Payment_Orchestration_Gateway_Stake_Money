# Paytouchpayin Integration Summary

## Overview
Paytouchpayin is integrated as a QR-based payin payment gateway. The integration handles dynamic QR generation, instant callbacks, and wallet management.

## Configuration

### 1. Environment Variables (backend/.env)
```env
PAYTOUCHPAYIN_BASE_URL=https://dashboard.shreefintechsolutions.com
PAYTOUCHPAYIN_TOKEN=izrfvcnddMzlf5B142yDH4PDkkoDUMPP
```

### 2. Callback URL
Configure this URL in Paytouchpayin dashboard:
```
https://api.moneystake.in/api/callback/paytouch2/payout
```

**Note**: This is a unified endpoint that handles both:
- Paytouchpayin payin callbacks
- PayTouch2 payout callbacks

## API Integration (Updated 2026)

### Endpoint
```
POST /api/payin/dynamic-qr-simple
```

### Request Format
```json
{
  "token": "izrfvcnddMzlf5B142yDH4PDkkoDUMPP",
  "mobile": "9876543210",
  "amount": 100,
  "txnid": "PTPIN1234567890",
  "name": "Customer Name"
}
```

### Response Format (Success)
```json
{
  "status": "SUCCESS",
  "message": "Dynamic QR Generated",
  "data": {
    "txnid": "PTPIN1234567890",
    "apitxnid": "DQR2361774598543258",
    "amount": "100.24",
    "upi_string": "upi://pay?ver=01&mode=04&tr=DQR2361774598543258&pa=vyapar.173506865983@hdfcbank&pn=Customer Name&mc=6540&am=100.24&qrMedium=02",
    "name": "Customer Name",
    "expire_at": 1774598843
  }
}
```

### Callback Format (Success)
```json
{
  "status": "success",
  "txnid": "PTPIN1234567890",
  "apitxnid": "DQR3281774329123961",
  "amount": 100.24,
  "charge": 0.24,
  "utr": "608373377074",
  "name": "customer@upi",
  "mobile": "9876543210",
  "product": "dynamicqrpayin",
  "remark": "Dynamic QR Payin",
  "status_text": "success",
  "created_at": "2026-03-24 10:42:03"
}
```

### Callback Format (Failed)
```json
{
  "status": "failed",
  "txnid": "PTPIN1234567890",
  "apitxnid": "DQR3281774323420213",
  "amount": 100.24,
  "charge": 0.24,
  "utr": null,
  "name": "customer@upi",
  "mobile": "9876543210",
  "product": "dynamicqrpayin",
  "remark": "QR Expired Automatically",
  "status_text": "failed",
  "created_at": "2026-03-24 09:07:00"
}
```

## Files Modified/Created

### 1. Service Layer
- **File**: `backend/paytouchpayin_service.py`
- **Purpose**: Handles API communication with Paytouchpayin
- **Key Methods**:
  - `create_payin_order()`: Creates order and generates QR
  - `generate_dynamic_qr()`: Calls Paytouchpayin API
  - `calculate_charges()`: Calculates merchant charges

### 2. Route Layer
- **File**: `backend/payin_routes.py`
- **Integration Point**: Line ~147
- **Mapping**:
  ```python
  elif pg_partner == 'PAYTOUCHPAYIN':
      result = paytouchpayin_service.create_payin_order(current_merchant, order_data)
  ```
- **Response Mapping**:
  ```python
  elif pg_partner == 'PAYTOUCHPAYIN':
      upi_link = ''
      intent_url = ''
      payment_link = result.get('redirect_url', payment_link_value)
  ```

### 3. Callback Handler
- **File**: `backend/paytouch2_callback_routes.py`
- **Endpoint**: `/api/callback/paytouch2/payout`
- **Method**: `handle_paytouchpayin_callback()`
- **Features**:
  - Detects payin vs payout callbacks automatically
  - Updates transaction status
  - Credits merchant unsettled wallet
  - Credits admin wallet with charges
  - Forwards callback to merchant's callback URL
  - Idempotency protection (prevents duplicate wallet credits)

## Payment Flow

1. **Order Creation**:
   - Merchant sends encrypted payin request
   - System decrypts and validates
   - Routes to Paytouchpayin service
   - Calculates our charges
   - Sends BASE amount to Paytouchpayin API
   - Paytouchpayin adds their charges
   - Returns QR redirect URL

2. **Customer Payment**:
   - Customer scans QR code
   - Completes UPI payment
   - QR expires after 5 minutes if not paid

3. **Callback Processing**:
   - Paytouchpayin sends instant callback
   - System updates transaction status
   - Credits merchant unsettled wallet (net amount)
   - Credits admin wallet (charges)
   - Forwards callback to merchant

4. **Merchant Callback**:
   - System forwards status to merchant's callback URL
   - Merchant updates their system

## Database Schema

### payin_transactions Table
```sql
- txn_id: Our transaction ID (PTPIN{timestamp}{merchant_id_last_4})
- order_id: Merchant's order ID
- merchant_id: Merchant identifier
- amount: Base amount (what merchant requested)
- charge_amount: Our charges
- net_amount: Amount merchant receives (amount - charges)
- pg_partner: 'paytouchpayin'
- pg_txn_id: Paytouchpayin's apitxnid
- bank_ref_no: UTR from callback
- status: INITIATED -> SUCCESS/FAILED
- created_at: Order creation time
- completed_at: Payment completion time
```

## Charge Calculation

1. **Our Charges**: Calculated from `commercial_charges` table based on merchant's scheme
2. **Paytouchpayin Charges**: Added by Paytouchpayin API (e.g., 100 -> 100.24)
3. **Customer Pays**: Final amount from Paytouchpayin (100.24)
4. **Merchant Receives**: Base amount minus our charges (100 - our_charge)

## Important Notes

1. **No Encryption**: Paytouchpayin API uses plain JSON (no AES encryption)
2. **Mobile Validation**: Must be exactly 10 digits
3. **Amount Format**: Sent as number (not string)
4. **Unique Transaction ID**: Must be unique for every request
5. **QR Expiry**: QR codes expire after 5 minutes
6. **Instant Callback**: Status updated immediately via callback
7. **Wallet Settlement**: T+1 settlement from unsettled to settled wallet
8. **Idempotency**: Duplicate callbacks are handled safely
9. **UPI String**: API returns `upi_string` field (not `redirect_url`) for QR generation
10. **UTR Uniqueness**: UTR cannot be reused across transactions
11. **API Endpoint**: Updated to `/api/payin/dynamic-qr-simple` (2026)

## Testing

### Test Script
```bash
cd backend
python test_paytouchpayin_simple.py
```

### Test Order Creation
```bash
cd backend
python test_paytouchpayin_full_flow.py
```

## Routing Configuration

To route a merchant to Paytouchpayin:

```sql
INSERT INTO service_routing (
    merchant_id, service_type, routing_type, pg_partner, priority, is_active
) VALUES (
    'MERCHANT_ID', 'PAYIN', 'SINGLE_USER', 'PAYTOUCHPAYIN', 1, TRUE
);
```

Or use the setup script:
```bash
python backend/setup_paytouchpayin_routing.py MERCHANT_ID
```

## Troubleshooting

### Common Issues

1. **"Payment order creation failed"**
   - Check if token is correct in .env
   - Verify mobile number is exactly 10 digits
   - Check backend logs for API response

2. **"Unknown column 'payment_url'"**
   - Fixed: We don't store payment_url in database
   - Only pg_txn_id is stored

3. **Callback not received**
   - Verify callback URL is configured in Paytouchpayin dashboard
   - Check if endpoint is accessible: `https://api.moneystake.in/api/callback/paytouch2/payout`
   - Check backend logs for callback data

4. **Wallet not credited**
   - Check if callback was received (check logs)
   - Verify transaction status is SUCCESS
   - Check merchant_wallet_transactions table

## API Documentation Reference

Full API documentation: See `QR PAYIN API DOCUMENTATION (Updated 2026)` provided by Paytouchpayin.

Key endpoints:
- **Generate QR**: `POST /api/payin/dynamic-qr`
- **Callback**: Instant callback to configured URL
