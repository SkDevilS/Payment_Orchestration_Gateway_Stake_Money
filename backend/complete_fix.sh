#!/bin/bash
# Complete fix for gevent and service

set -e

echo "=========================================="
echo "Complete Fix for MoneyStake API"
echo "=========================================="
echo ""

cd /var/www/moneystake/moneystake/backend

# Step 1: Upgrade gevent
echo "Step 1: Upgrading gevent..."
source venv/bin/activate
pip3 install --upgrade "gevent>=24.10.1" greenlet
gevent_version=$(python3 -c "import gevent; print(gevent.__version__)")
echo "✅ gevent version: $gevent_version"
echo ""

# Step 2: Update systemd service
echo "Step 2: Updating systemd service..."
sudo cp moneystake-api.service /etc/systemd/system/moneystake-api.service
sudo systemctl daemon-reload
echo "✅ Service file updated"
echo ""

# Step 3: Restart service
echo "Step 3: Restarting service..."
sudo systemctl stop moneystake-api || true
sleep 2
sudo systemctl start moneystake-api
sleep 3
echo ""

# Step 4: Check status
echo "Step 4: Checking service status..."
sudo systemctl status moneystake-api --no-pager -l
echo ""

# Step 5: Test health endpoint
echo "Step 5: Testing health endpoint..."
for i in {1..5}; do
    if curl -s http://localhost:5000/health > /dev/null 2>&1; then
        echo "✅ Health endpoint responding!"
        curl -s http://localhost:5000/health | python3 -m json.tool
        break
    else
        echo "Waiting for service to start... ($i/5)"
        sleep 2
    fi
done
echo ""

echo "=========================================="
echo "✅ Fix complete!"
echo "=========================================="
echo ""
echo "Check logs with: sudo journalctl -u moneystake-api -f"
