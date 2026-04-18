#!/bin/bash
# Deploy ViyonaPay 401 retry fix

echo "=================================================="
echo "Deploying ViyonaPay 401 Retry Fix"
echo "=================================================="

# Check if running as root or with sudo
if [ "$EUID" -ne 0 ]; then 
    echo "⚠️  This script should be run with sudo"
    echo "Usage: sudo bash deploy_viyonapay_401_fix.sh"
    exit 1
fi

# Backup current file
echo ""
echo "📦 Creating backup..."
cp /home/ubuntu/backend/viyonapay_service.py /home/ubuntu/backend/viyonapay_service.py.backup.$(date +%Y%m%d_%H%M%S)
echo "✅ Backup created"

# Copy updated file
echo ""
echo "📝 Deploying updated viyonapay_service.py..."
cp viyonapay_service.py /home/ubuntu/backend/viyonapay_service.py
chown ubuntu:ubuntu /home/ubuntu/backend/viyonapay_service.py
echo "✅ File deployed"

# Restart gunicorn
echo ""
echo "🔄 Restarting gunicorn service..."
systemctl restart gunicorn
sleep 3

# Check service status
echo ""
echo "🔍 Checking service status..."
if systemctl is-active --quiet gunicorn; then
    echo "✅ Gunicorn is running"
else
    echo "❌ Gunicorn failed to start"
    echo ""
    echo "Last 20 lines of logs:"
    journalctl -u gunicorn -n 20 --no-pager
    exit 1
fi

# Show recent logs
echo ""
echo "📋 Recent logs (last 10 lines):"
journalctl -u gunicorn -n 10 --no-pager

echo ""
echo "=================================================="
echo "✅ Deployment completed successfully!"
echo "=================================================="
echo ""
echo "The fix adds automatic retry logic for 401 errors:"
echo "  - Detects 401 Unauthorized responses"
echo "  - Automatically refreshes the access token"
echo "  - Retries the request once with new token"
echo ""
echo "Monitor logs for: 'Token rejected (401), refreshing token and retrying...'"
echo ""
echo "To monitor live logs:"
echo "  sudo journalctl -u gunicorn -f"
echo ""
