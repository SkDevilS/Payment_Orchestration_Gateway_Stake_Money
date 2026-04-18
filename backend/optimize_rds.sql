-- RDS MySQL Optimization Script
-- Run this on your RDS instance to optimize performance

-- 1. Check current configuration
SHOW VARIABLES LIKE 'max_connections';
SHOW VARIABLES LIKE 'innodb_buffer_pool_size';
SHOW VARIABLES LIKE 'query_cache%';

-- 2. Recommended settings for t3.large (8GB RAM)
-- Note: Some settings require RDS parameter group modification

-- For t3.large with 8GB RAM:
-- max_connections = 945 (default, good)
-- innodb_buffer_pool_size = 5.5GB (70% of RAM, set via parameter group)

-- 3. Enable query cache (if not already enabled)
-- Note: This requires parameter group modification in AWS Console
-- query_cache_type = 1
-- query_cache_size = 67108864 (64MB)

-- 4. Check current slow queries
SELECT * FROM mysql.slow_log ORDER BY start_time DESC LIMIT 10;

-- 5. Check table sizes
SELECT 
    table_name AS 'Table',
    ROUND(((data_length + index_length) / 1024 / 1024), 2) AS 'Size (MB)',
    table_rows AS 'Rows'
FROM information_schema.TABLES
WHERE table_schema = DATABASE()
ORDER BY (data_length + index_length) DESC;

-- 6. Check index usage
SELECT 
    TABLE_NAME,
    INDEX_NAME,
    SEQ_IN_INDEX,
    COLUMN_NAME,
    CARDINALITY
FROM information_schema.STATISTICS
WHERE TABLE_SCHEMA = DATABASE()
ORDER BY TABLE_NAME, INDEX_NAME, SEQ_IN_INDEX;

-- 7. Check for missing indexes (tables without indexes)
SELECT 
    t.TABLE_NAME,
    t.TABLE_ROWS
FROM information_schema.TABLES t
LEFT JOIN information_schema.STATISTICS s 
    ON t.TABLE_SCHEMA = s.TABLE_SCHEMA 
    AND t.TABLE_NAME = s.TABLE_NAME
WHERE t.TABLE_SCHEMA = DATABASE()
    AND s.INDEX_NAME IS NULL
    AND t.TABLE_TYPE = 'BASE TABLE';

-- 8. Optimize all tables
OPTIMIZE TABLE payin_transactions;
OPTIMIZE TABLE payout_transactions;
OPTIMIZE TABLE merchant_wallet_transactions;
OPTIMIZE TABLE admin_wallet_transactions;
OPTIMIZE TABLE callback_logs;
OPTIMIZE TABLE service_routing;
OPTIMIZE TABLE admin_activity_logs;
OPTIMIZE TABLE merchants;
OPTIMIZE TABLE admin_users;

-- 9. Analyze all tables for query optimization
ANALYZE TABLE payin_transactions;
ANALYZE TABLE payout_transactions;
ANALYZE TABLE merchant_wallet_transactions;
ANALYZE TABLE admin_wallet_transactions;
ANALYZE TABLE callback_logs;
ANALYZE TABLE service_routing;
ANALYZE TABLE admin_activity_logs;
ANALYZE TABLE merchants;
ANALYZE TABLE admin_users;

-- 10. Check current connections
SHOW PROCESSLIST;

-- 11. Check InnoDB status
SHOW ENGINE INNODB STATUS\G

-- 12. Performance recommendations
-- After running this script, check AWS RDS Performance Insights
-- Enable Enhanced Monitoring for detailed metrics
-- Consider upgrading to m7g.large for consistent performance (no CPU throttling)
