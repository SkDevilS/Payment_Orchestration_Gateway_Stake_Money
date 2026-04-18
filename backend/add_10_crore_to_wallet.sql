-- Script to add 10 Crore (1,000,000,000 INR) to admin wallet
-- Execute this SQL script directly on the database

-- Step 1: Check current balance
SELECT 
    admin_id,
    main_balance as current_balance,
    main_balance + 1000000000.00 as new_balance
FROM admin_wallet 
WHERE admin_id = 'admin';

-- Step 2: Update admin wallet balance (add 10 crore)
UPDATE admin_wallet 
SET main_balance = main_balance + 1000000000.00
WHERE admin_id = 'admin';

-- Step 3: Insert transaction record
INSERT INTO admin_wallet_transactions (
    admin_id,
    txn_id,
    txn_type,
    amount,
    balance_before,
    balance_after,
    description,
    reference_id,
    created_at
)
SELECT 
    'admin',
    CONCAT('AWT', LPAD(FLOOR(RAND() * 1000000000), 9, '0')),
    'CREDIT',
    1000000000.00,
    main_balance - 1000000000.00,
    main_balance,
    'Manual credit: Adding 10 Crore to admin wallet',
    'MANUAL_CREDIT_10CR',
    NOW()
FROM admin_wallet
WHERE admin_id = 'admin';

-- Step 4: Verify the update
SELECT 
    admin_id,
    main_balance,
    unsettled_balance,
    updated_at
FROM admin_wallet 
WHERE admin_id = 'admin';

-- Step 5: Check the transaction record
SELECT 
    txn_id,
    txn_type,
    amount,
    balance_before,
    balance_after,
    description,
    reference_id,
    created_at
FROM admin_wallet_transactions
WHERE admin_id = 'admin'
ORDER BY created_at DESC
LIMIT 5;
