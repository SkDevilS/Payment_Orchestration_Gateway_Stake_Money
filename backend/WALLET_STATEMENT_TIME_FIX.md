# Wallet Statement Time Display Fix

## Issue
The wallet statement was showing incorrect time format because datetime objects were being returned directly from the database without proper formatting.

## Solution
Applied the same time formatting implementation used in payin reports to wallet statement endpoints.

## Changes Made

### 1. Admin Wallet Statement (`get_admin_wallet_statement`)
- Added `.isoformat()` formatting for `created_at` field
- Added numeric field formatting for consistency
- Now matches the exact implementation from payin reports

### 2. Merchant Wallet Statement (`get_merchant_wallet_statement`)
- Added `.isoformat()` formatting for `created_at` field
- Added numeric field formatting for consistency
- Ensures consistent time display across all wallet transactions

## Implementation Details

```python
# Format datetime fields to ISO format (same as payin reports)
for txn in transactions:
    if txn.get('created_at'):
        txn['created_at'] = txn['created_at'].isoformat()
    # Format numeric fields
    txn['amount'] = float(txn['amount']) if txn.get('amount') else 0.0
```

This matches the exact implementation from `payin_routes.py`:
```python
if txn.get('created_at'):
    txn['created_at'] = txn['created_at'].isoformat()
```

## Testing
- Verify admin wallet statement shows correct time format
- Verify merchant wallet statement shows correct time format
- Confirm time format matches payin reports display

## Files Modified
- `backend/wallet_routes.py`
