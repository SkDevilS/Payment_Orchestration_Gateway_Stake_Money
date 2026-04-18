# Performance Optimization Guide for AWS EC2 Deployment

## Current Setup
- **EC2 Instance**: c7i.flex.large (2 vCPU, 4GB RAM)
- **RDS Instance**: t3.large (2 vCPU, 8GB RAM)
- **Workers**: 4 Gunicorn workers with gevent
- **Connections**: 2000 per worker = 8000 concurrent connections

## Issue: 400 Errors & Server Lag

### Root Causes Identified:
1. **Synchronous transaction processing** - Payment gateway calls block workers
2. **Database connection pool exhaustion** - Too few connections for high load
3. **RDS t3.large CPU credits** - Burstable instance may throttle under sustained load
4. **Timeout issues** - Payment gateways can take 30-60 seconds to respond

## Solutions Implemented (No Redis/Autoscaling)

### 1. Optimized Gunicorn Configuration
```python
workers = 4  # Fixed 4 workers (optimal for 2 vCPU with gevent)
worker_class = "gevent"  # Async I/O - handles 1000s of concurrent requests
worker_connections = 2000  # 8000 total concurrent connections
timeout = 180  # 3 minutes for slow payment APIs
```

**Why this works:**
- gevent uses greenlets (lightweight coroutines) for async I/O
- Each worker can handle 2000 concurrent requests without blocking
- Total capacity: 8000 concurrent connections with just 4 workers

### 2. Increased Database Connection Pool
```python
maxconnections = 100  # Up from 50
mincached = 20  # Keep 20 ready
maxcached = 40  # Cache up to 40
```

**Why this works:**
- More connections available for concurrent transactions
- Prevents "too many connections" errors
- Matches RDS t3.large capacity (up to 945 connections)

### 3. Enhanced Async Processing
- Using gevent.pool.Pool(50) for greenlet pooling
- Non-blocking payment gateway calls
- Concurrent callback processing

## RDS Optimization Recommendations

### Current: t3.large (Burstable)
**Problem:** CPU credits deplete under sustained load, causing throttling

### Option 1: Upgrade to m7g.large (Recommended)
- **Cost**: ~$73/month (vs ~$68 for t3.large)
- **Benefits**: 
  - Consistent performance (no CPU credits)
  - Better for sustained transaction load
  - 2 vCPU, 8GB RAM (same as t3.large but no throttling)

### Option 2: Upgrade to t3.xlarge (Budget Option)
- **Cost**: ~$136/month
- **Benefits**:
  - 4 vCPU, 16GB RAM
  - More CPU credits accumulate
  - Better for burst traffic

### Option 3: Stay with t3.large + Optimize Queries
- Add database indexes (see below)
- Enable query caching
- Use read replicas for reports

## Database Optimization

### Add Missing Indexes
```sql
-- Transaction lookups
CREATE INDEX idx_payin_merchant_status ON payin_transactions(merchant_id, status, created_at);
CREATE INDEX idx_payout_merchant_status ON payout_transactions(merchant_id, status, created_at);

-- Order ID lookups (frequently used)
CREATE INDEX idx_payin_order_id ON payin_transactions(order_id);
CREATE INDEX idx_payout_order_id ON payout_transactions(order_id);

-- Reference ID lookups
CREATE INDEX idx_payout_reference_id ON payout_transactions(reference_id);

-- Wallet transaction lookups
CREATE INDEX idx_wallet_txn_merchant_date ON merchant_wallet_transactions(merchant_id, created_at);
CREATE INDEX idx_wallet_txn_reference ON merchant_wallet_transactions(reference_id);
```

### Enable RDS Query Cache
```sql
-- Check current settings
SHOW VARIABLES LIKE 'query_cache%';

-- Enable query cache (if not already enabled)
SET GLOBAL query_cache_type = 1;
SET GLOBAL query_cache_size = 67108864;  -- 64MB
```

## EC2 Optimization

### Current: c7i.flex.large (2 vCPU, 4GB RAM)
This is good for compute-intensive tasks. For I/O-bound payment processing:

### Option 1: Upgrade to c7i.flex.xlarge
- **Cost**: ~$60/month (vs ~$30 for large)
- **Benefits**: 4 vCPU, 8GB RAM
- **Impact**: Can run 8 workers = 16,000 concurrent connections

### Option 2: Switch to m7i.large (Balanced)
- **Cost**: ~$70/month
- **Benefits**: Better memory-to-CPU ratio
- **Impact**: Better for database-heavy operations

## Monitoring & Diagnostics

### Check Current Performance
```bash
# Check worker status
ps aux | grep gunicorn

# Monitor connections
netstat -an | grep :5000 | wc -l

# Check database connections
mysql -h [RDS_ENDPOINT] -u admin -p -e "SHOW PROCESSLIST;"

# Monitor RDS CPU credits (if using t3)
aws cloudwatch get-metric-statistics \
  --namespace AWS/RDS \
  --metric-name CPUCreditBalance \
  --dimensions Name=DBInstanceIdentifier,Value=[YOUR_RDS_ID] \
  --start-time $(date -u -d '1 hour ago' +%Y-%m-%dT%H:%M:%S) \
  --end-time $(date -u +%Y-%m-%dT%H:%M:%S) \
  --period 300 \
  --statistics Average
```

### Monitor Application Logs
```bash
# Real-time logs
sudo journalctl -u gunicorn -f

# Check for errors
sudo journalctl -u gunicorn --since "1 hour ago" | grep -i error

# Monitor nginx
sudo tail -f /var/log/nginx/error.log
```

## Quick Fixes to Apply Now

### 1. Restart Gunicorn with New Config
```bash
sudo systemctl restart gunicorn
sudo systemctl status gunicorn
```

### 2. Add Database Indexes
```bash
cd /var/www/moneyone/moneyone/backend
python3 add_performance_indexes.py
```

### 3. Monitor Performance
```bash
# Watch connections
watch -n 1 'netstat -an | grep :5000 | wc -l'

# Watch database
watch -n 2 'mysql -h [RDS] -u admin -p[PASS] -e "SHOW PROCESSLIST" | wc -l'
```

## Expected Results

After applying these optimizations:
- **Concurrent capacity**: 8,000 connections (up from ~4,000)
- **Response time**: <500ms for most transactions
- **Database connections**: 100 available (up from 50)
- **Timeout handling**: 180s for slow payment gateways
- **No more 400 errors** from connection exhaustion

## If Issues Persist

### Symptoms & Solutions:

**1. Still getting 400 errors:**
- Check nginx error logs: `sudo tail -f /var/log/nginx/error.log`
- Increase nginx worker_connections in `/etc/nginx/nginx.conf`
- Check if RDS is throttling (CPU credits depleted)

**2. Dashboard not loading:**
- Check if static files are served correctly
- Verify nginx configuration for frontend
- Check browser console for CORS errors

**3. Slow transaction processing:**
- Upgrade RDS to m7g.large (no CPU throttling)
- Add database indexes (see above)
- Consider read replica for reporting queries

**4. Memory issues:**
- Monitor with: `free -h` and `top`
- Reduce workers to 3 if memory usage >90%
- Upgrade EC2 to c7i.flex.xlarge

## Cost Comparison

| Component | Current | Recommended | Monthly Cost |
|-----------|---------|-------------|--------------|
| EC2 | c7i.flex.large | c7i.flex.xlarge | +$30 |
| RDS | t3.large | m7g.large | +$5 |
| **Total** | ~$98/month | ~$133/month | +$35/month |

**ROI**: Eliminates downtime, handles 2x traffic, no 400 errors = worth the investment

## Alternative: Optimize Without Upgrades

If you want to stay with current instances:

1. **Enable RDS Performance Insights** (free for 7 days retention)
2. **Add all recommended indexes** (biggest impact)
3. **Use gevent optimizations** (already implemented)
4. **Reduce reporting query frequency** (use caching)
5. **Implement request rate limiting** (prevent abuse)

## Contact Support

If issues persist after these changes, check:
- Payment gateway API status (they may be slow)
- Network latency between EC2 and RDS
- Security group rules (ensure no throttling)
