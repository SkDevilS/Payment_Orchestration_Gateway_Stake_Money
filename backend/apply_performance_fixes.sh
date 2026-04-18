#!/bin/bash
# Apply Performance Fixes Script
# Run this script to apply all optimizations

set -e

echo "=========================================="
echo "MoneyOne Performance Optimization Script"
echo "=========================================="
echo ""

# Check if running as root
if [ "$EUID" -eq 0 ]; then 
   echo "⚠️  Please do not run as root"
   exit 1
fi

# Get script directory
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

echo "📍 Working directory: $SCRIPT_DIR"
echo ""

# Step 1: Install gevent
echo "Step 1: Installing gevent..."
pip3 install gevent==23.9.1 greenlet==3.0.3
echo "✅ gevent installed"
echo ""

# Step 2: Add database indexes
echo "Step 2: Adding database performance indexes..."
python3 add_performance_indexes.py
echo "✅ Database indexes added"
echo ""

# Step 3: Restart gunicorn
echo "Step 3: Restarting gunicorn service..."
sudo systemctl restart gunicorn
sleep 3
sudo systemctl status gunicorn --no-pager
echo "✅ Gunicorn restarted"
echo ""

# Step 4: Reload nginx
echo "Step 4: Reloading nginx..."
sudo nginx -t
sudo systemctl reload nginx
echo "✅ Nginx reloaded"
echo ""

# Step 5: Test health endpoint
echo "Step 5: Testing health endpoint..."
sleep 2
curl -s http://localhost:5000/health | python3 -m json.tool
echo ""
echo "✅ Health check passed"
echo ""

echo "=========================================="
echo "✅ Performance optimization complete!"
echo "=========================================="
echo ""
echo "Next steps:"
echo "1. Monitor logs: sudo journalctl -u gunicorn -f"
echo "2. Check connections: watch -n 1 'netstat -an | grep :5000 | wc -l'"
echo "3. Test load: ab -n 1000 -c 100 http://localhost:5000/health"
echo ""
