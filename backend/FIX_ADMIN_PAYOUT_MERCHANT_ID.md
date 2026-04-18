# Fix Admin Personal Payout Foreign Key Error

## Problem
When processing admin personal payouts, the system throws this error:
```
(1452, 'Cannot add or update a child row: a foreign key constraint fails 
(`moneystake_db`.`payout_transactions`, CONSTRAINT `payout_transactions_ibfk_1` 
FOREIGN KEY (`merchant_id`) REFERENCES `merchants` (`merchant_id`) ON DELETE CASCADE)')
```

## Root Cause
The `payout_transactions` table has a foreign key constraint on `merchant_id` that requires it to reference the `merchants` table. However, admin personal payouts don't have a merchant - they only have an `admin_id`. The INSERT statement was not explicitly setting `merchant_id` to NULL, causing the foreign key constraint to fail.

## Solution Applied

### 1. Database Schema Fix
Run the migration script to fix the foreign key constraint:

```bash
cd backend
python3 fix_payout_merchant_id_constraint.py
```

This script will:
- Drop the existing foreign key constraint `payout_transactions_ibfk_1`
- Ensure `merchant_id` column allows NULL values
- Add back the foreign key constraint with proper NULL handling
- Allow admin personal payouts to have NULL `merchant_id`

### 2. Code Fix
Updated `backend/payout_routes.py` in the `admin_personal_payout()` function:
- Explicitly set `merchant_id` to NULL in the INSERT statement
- This ensures admin personal payouts don't try to reference a non-existent merchant

## Verification

After running the fix, test admin personal payout:

1. Login to admin panel
2. Go to Personal Payout
3. Select a bank account
4. Enter amount and TPIN
5. Submit payout

The payout should now process successfully without the foreign key error.

## Technical Details

### Before Fix
```sql
INSERT INTO payout_transactions 
(txn_id, reference_id, order_id, admin_id, amount, ...)
VALUES (%s, %s, %s, %s, %s, ...)
-- merchant_id was not specified, causing constraint violation
```

### After Fix
```sql
INSERT INTO payout_transactions 
(txn_id, reference_id, order_id, merchant_id, admin_id, amount, ...)
VALUES (%s, %s, %s, NULL, %s, %s, ...)
-- merchant_id explicitly set to NULL for admin payouts
```

### Foreign Key Constraint
```sql
-- New constraint allows NULL merchant_id
ALTER TABLE payout_transactions 
ADD CONSTRAINT fk_payout_merchant 
FOREIGN KEY (merchant_id) 
REFERENCES merchants(merchant_id) 
ON DELETE CASCADE
```

This maintains referential integrity for merchant payouts while allowing admin personal payouts to have NULL `merchant_id`.
