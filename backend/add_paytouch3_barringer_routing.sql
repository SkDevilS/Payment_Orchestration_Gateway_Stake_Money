-- Add Paytouch3_Barringer Service Routing
-- This script helps you route merchants to Paytouch3_Barringer for payout

-- ============================================
-- OPTION 1: Route a specific merchant to Paytouch3_Barringer
-- ============================================

-- Replace 'YOUR_MERCHANT_ID' with actual merchant ID
INSERT INTO service_routing (merchant_id, service_type, routing_type, pg_partner, priority, is_active)
VALUES ('YOUR_MERCHANT_ID', 'PAYOUT', 'SINGLE_USER', 'Paytouch3_Barringer', 1, TRUE)
ON DUPLICATE KEY UPDATE
    pg_partner = 'Paytouch3_Barringer',
    is_active = TRUE,
    updated_at = CURRENT_TIMESTAMP;

-- Deactivate other payout gateways for this merchant
UPDATE service_routing
SET is_active = FALSE, updated_at = CURRENT_TIMESTAMP
WHERE merchant_id = 'YOUR_MERCHANT_ID'
AND service_type = 'PAYOUT'
AND routing_type = 'SINGLE_USER'
AND pg_partner != 'Paytouch3_Barringer';


-- ============================================
-- OPTION 2: Route ALL merchants to Paytouch3_Barringer (default gateway)
-- ============================================

INSERT INTO service_routing (merchant_id, service_type, routing_type, pg_partner, priority, is_active)
VALUES (NULL, 'PAYOUT', 'ALL_USERS', 'Paytouch3_Barringer', 1, TRUE)
ON DUPLICATE KEY UPDATE
    pg_partner = 'Paytouch3_Barringer',
    is_active = TRUE,
    updated_at = CURRENT_TIMESTAMP;

-- Deactivate other payout gateways for all users
UPDATE service_routing
SET is_active = FALSE, updated_at = CURRENT_TIMESTAMP
WHERE merchant_id IS NULL
AND service_type = 'PAYOUT'
AND routing_type = 'ALL_USERS'
AND pg_partner != 'Paytouch3_Barringer';


-- ============================================
-- OPTION 3: Route multiple specific merchants
-- ============================================

-- Merchant 1
INSERT INTO service_routing (merchant_id, service_type, routing_type, pg_partner, priority, is_active)
VALUES ('MERCHANT_ID_1', 'PAYOUT', 'SINGLE_USER', 'Paytouch3_Barringer', 1, TRUE)
ON DUPLICATE KEY UPDATE pg_partner = 'Paytouch3_Barringer', is_active = TRUE, updated_at = CURRENT_TIMESTAMP;

-- Merchant 2
INSERT INTO service_routing (merchant_id, service_type, routing_type, pg_partner, priority, is_active)
VALUES ('MERCHANT_ID_2', 'PAYOUT', 'SINGLE_USER', 'Paytouch3_Barringer', 1, TRUE)
ON DUPLICATE KEY UPDATE pg_partner = 'Paytouch3_Barringer', is_active = TRUE, updated_at = CURRENT_TIMESTAMP;

-- Merchant 3
INSERT INTO service_routing (merchant_id, service_type, routing_type, pg_partner, priority, is_active)
VALUES ('MERCHANT_ID_3', 'PAYOUT', 'SINGLE_USER', 'Paytouch3_Barringer', 1, TRUE)
ON DUPLICATE KEY UPDATE pg_partner = 'Paytouch3_Barringer', is_active = TRUE, updated_at = CURRENT_TIMESTAMP;


-- ============================================
-- OPTION 4: Enable Paytouch3_Barringer for admin personal payouts
-- ============================================

INSERT INTO service_routing (merchant_id, service_type, routing_type, pg_partner, priority, is_active)
VALUES (NULL, 'PAYOUT', 'ADMIN', 'Paytouch3_Barringer', 1, TRUE)
ON DUPLICATE KEY UPDATE
    is_active = TRUE,
    updated_at = CURRENT_TIMESTAMP;


-- ============================================
-- VERIFICATION QUERIES
-- ============================================

-- Check all Paytouch3_Barringer routing configurations
SELECT 
    id,
    merchant_id,
    service_type,
    routing_type,
    pg_partner,
    priority,
    is_active,
    created_at,
    updated_at
FROM service_routing
WHERE pg_partner = 'Paytouch3_Barringer'
ORDER BY routing_type, merchant_id;

-- Check which merchants are routed to Paytouch3_Barringer
SELECT 
    sr.merchant_id,
    m.full_name,
    m.email,
    sr.service_type,
    sr.routing_type,
    sr.is_active
FROM service_routing sr
LEFT JOIN merchants m ON sr.merchant_id = m.merchant_id
WHERE sr.pg_partner = 'Paytouch3_Barringer'
AND sr.is_active = TRUE
ORDER BY sr.merchant_id;

-- Check all active payout routing configurations
SELECT 
    sr.merchant_id,
    m.full_name,
    sr.routing_type,
    sr.pg_partner,
    sr.priority,
    sr.is_active
FROM service_routing sr
LEFT JOIN merchants m ON sr.merchant_id = m.merchant_id
WHERE sr.service_type = 'PAYOUT'
AND sr.is_active = TRUE
ORDER BY sr.routing_type, sr.priority, sr.merchant_id;


-- ============================================
-- ROLLBACK / SWITCH BACK TO ANOTHER GATEWAY
-- ============================================

-- Switch a specific merchant back to Paytouch2
UPDATE service_routing
SET pg_partner = 'Paytouch2', updated_at = CURRENT_TIMESTAMP
WHERE merchant_id = 'YOUR_MERCHANT_ID'
AND service_type = 'PAYOUT'
AND routing_type = 'SINGLE_USER';

-- Switch all merchants back to Paytouch2
UPDATE service_routing
SET pg_partner = 'Paytouch2', updated_at = CURRENT_TIMESTAMP
WHERE merchant_id IS NULL
AND service_type = 'PAYOUT'
AND routing_type = 'ALL_USERS';

-- Deactivate Paytouch3_Barringer for a specific merchant
UPDATE service_routing
SET is_active = FALSE, updated_at = CURRENT_TIMESTAMP
WHERE merchant_id = 'YOUR_MERCHANT_ID'
AND service_type = 'PAYOUT'
AND pg_partner = 'Paytouch3_Barringer';

-- Deactivate Paytouch3_Barringer for all merchants
UPDATE service_routing
SET is_active = FALSE, updated_at = CURRENT_TIMESTAMP
WHERE service_type = 'PAYOUT'
AND pg_partner = 'Paytouch3_Barringer';


-- ============================================
-- USEFUL QUERIES FOR MONITORING
-- ============================================

-- Count merchants using each payout gateway
SELECT 
    pg_partner,
    COUNT(*) as merchant_count
FROM service_routing
WHERE service_type = 'PAYOUT'
AND routing_type = 'SINGLE_USER'
AND is_active = TRUE
GROUP BY pg_partner
ORDER BY merchant_count DESC;

-- List all merchants without payout routing
SELECT 
    m.merchant_id,
    m.full_name,
    m.email
FROM merchants m
LEFT JOIN service_routing sr ON m.merchant_id = sr.merchant_id 
    AND sr.service_type = 'PAYOUT' 
    AND sr.is_active = TRUE
WHERE m.is_active = TRUE
AND sr.id IS NULL
ORDER BY m.full_name;

-- Check recent Paytouch3_Barringer transactions
SELECT 
    txn_id,
    merchant_id,
    amount,
    status,
    pg_txn_id,
    created_at,
    completed_at
FROM payout_transactions
WHERE pg_partner = 'Paytouch3_Barringer'
ORDER BY created_at DESC
LIMIT 20;
