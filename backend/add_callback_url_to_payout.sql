-- Add callback_url column to payout_transactions table
-- This allows merchants to provide a transaction-specific callback URL for direct payouts

-- Check if column exists before adding (run this query first to check):
-- SELECT COUNT(*) FROM information_schema.COLUMNS 
-- WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'payout_transactions' AND COLUMN_NAME = 'callback_url';

-- Add callback_url column (run only if column doesn't exist)
ALTER TABLE payout_transactions
ADD COLUMN callback_url VARCHAR(500) NULL AFTER purpose;

-- Add index on callback_url for faster lookups when processing callbacks
ALTER TABLE payout_transactions
ADD INDEX idx_callback_url (callback_url);
