# PayTouchPayin API Update - March 2026

## Summary
PayTouchPayin team has updated their API endpoint and response format. This document summarizes the changes made to our integration.

## API Changes

### 1. Endpoint Change
- **Old**: `POST /api/payin/dynamic-qr`
- **New**: `POST /api/payin/dynamic-qr-simple`

### 2. Response Format Change
The API response structure has changed:

**Old Response:**
```json
{
  "status": "SUCCESS",
  "message": "Dynamic QR Generated",
  "data": {
    "txnid": "TXN123",
    "apitxnid": "DQR123",
    "amount": "100.24",
    "redirect_url": "https://dashboard.shreefintechsolutions.com/pay/dynamicqr/DQR123",
    "name": "Customer",
    "expire_at": 1774330810
  }
}
```

**New Response:**
```json
{
  "status": "SUCCESS",
  "message": "Dynamic QR Generated",
  "data": {
    "txnid": "TXN123",
    "apitxnid": "DQR123",
    "amount": "100.37",
    "upi_string": "upi://pay?ver=01&mode=04&tr=DQR123&pa=vyapar.173506865983@hdfcbank&pn=Customer&mc=6540&am=100.37&qrMedium=02",
    "name": "Customer",
    "expire_at": 1774598843
  }
}
```

**Key Difference**: 
- `redirect_url` field removed
- `upi_string` field added (contains UPI payment string for QR generation)

### 3. Request Format (No Change)
Request format remains the same:
```json
{
  "token": "API_TOKEN",
  "mobile": "9876543210",
  "amount": 100,
  "txnid": "UNIQUE_TXN_ID",
  "name": "Customer Name"
}
```

## Code Changes Made

### 1. Service Layer (`backend/paytouchpayin_service.py`)

#### Updated `generate_dynamic_qr()` method:
- Changed endpoint from `/api/payin/dynamic-qr` to `/api/payin/dynamic-qr-simple`
- Updated docstring to reflect new response format with `upi_string`

#### Updated `create_payin_order()` method:
- Changed response handling to extract `upi_string` instead of `redirect_url`
- Return value now includes:
  - `upi_string`: UPI payment string for QR generation
  - `payment_link`: Set to `upi_string` for consistency
  - `redirect_url`: Set to `upi_string` for backward compatibility

### 2. Test File (`backend/test_paytouchpayin_simple.py`)

Updated test script:
- Changed endpoint to `/api/payin/dynamic-qr-simple`
- Changed amount from string `"10"` to number `20`
- Updated response validation to check for `upi_string` instead of `redirect_url`
- Updated success message to display UPI string

### 3. Documentation (`backend/PAYTOUCHPAYIN_INTEGRATION_SUMMARY.md`)

Updated documentation:
- Added "Updated 2026" marker
- Changed endpoint to `/api/payin/dynamic-qr-simple`
- Updated response format examples to show `upi_string`
- Added new important notes:
  - UPI String field usage
  - UTR uniqueness requirement
  - API endpoint update note

### 4. Callback Handler (`backend/paytouch2_callback_routes.py`)

**No changes required** - Callback format remains the same:
```json
{
  "status": "success",
  "txnid": "TXN123",
  "apitxnid": "DQR123",
  "amount": 100.37,
  "charge": 0.37,
  "utr": "608373377074",
  "name": "customer@upi",
  "mobile": "9876543210",
  "product": "dynamicqrpayin",
  "remark": "Dynamic QR Payin",
  "status_text": "success",
  "created_at": "2026-03-24 10:42:03"
}
```

## Testing

Run the updated test script to verify the integration:

```bash
cd backend
python test_paytouchpayin_simple.py
```

Expected output:
- Status: SUCCESS
- Response includes `upi_string` field
- Amount shows with charges added (e.g., 20 → 20.37)

## Backward Compatibility

The changes maintain backward compatibility:
- `payment_link` field still provided (now contains UPI string)
- `redirect_url` field still provided for backward compatibility (now contains UPI string)
- Existing merchant integrations will continue to work

## Important Notes

1. **UPI String Usage**: The `upi_string` can be used to:
   - Generate QR codes for display
   - Create deep links for UPI apps
   - Direct payment initiation

2. **Amount Handling**: PayTouchPayin adds their charges to the base amount:
   - Merchant sends: ₹100
   - Customer pays: ₹100.37 (includes PayTouchPayin charges)
   - Merchant receives: ₹100 - our charges

3. **QR Expiry**: QR codes still expire after 5 minutes

4. **Callback**: Instant callback is still sent when payment is completed or expired

## Files Modified

1. `backend/paytouchpayin_service.py` - Service layer
2. `backend/test_paytouchpayin_simple.py` - Test script
3. `backend/PAYTOUCHPAYIN_INTEGRATION_SUMMARY.md` - Documentation
4. `backend/PAYTOUCHPAYIN_API_UPDATE_2026.md` - This file (new)

## Next Steps

1. Test the integration with the updated endpoint
2. Verify QR generation works with the new `upi_string` format
3. Monitor callbacks to ensure they still work correctly
4. Update any frontend code that displays QR codes to use the `upi_string` field

## Contact

For any issues with the new API, contact PayTouchPayin support team.
