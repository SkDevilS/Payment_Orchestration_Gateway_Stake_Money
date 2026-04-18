#!/bin/bash
# Fix gevent version and restart service

set -e

echo "=========================================="
echo "Fixing gevent Version Issue"
echo "=========================================="
echo ""

cd /var/www/moneystake/moneystake/backend

# Activate virtual environment
echo "1. Activating virtual environment..."
source venv/bin/activate
echo "✅ Virtual environment activated"
echo ""

# Upgrade gevent to latest version
echo "2. Upgrading gevent to version 24.10.1 or higher..."
pip3 install --upgrade "gevent>=24.10.1"
echo "✅ gevent upgraded"
echo ""

# Verify gevent version
echo "3. Verifying gevent version..."
python3 -c "import gevent; print(f'gevent version: {gevent.__version__}')"
echo ""

# Check if systemd service exists
if [ -f "/etc/systemd/system/moneystake-api.service" ]; then
    echo "4. Restarting moneystake-api service..."
    sudo systemctl daemon-reload
    sudo systemctl restart moneystake-api
    sleep 3
    sudo systemctl status moneystake-api --no-pager
elif [ -f "/etc/systemd/system/gunicorn.service" ]; then
    echo "4. Restarting gunicorn service..."
    sudo systemctl daemon-reload
    sudo systemctl restart gunicorn
    sleep 3
    sudo systemctl status gunicorn --no-pager
else
    echo "4. No systemd service found. Starting gunicorn manually..."
    pkill -f gunicorn || true
    sleep 2
    gunicorn --config gunicorn_config.py app:app --daemon
    sleep 2
    ps aux | grep gunicorn | grep -v grep
fi
echo ""

# Test health endpoint
echo "5. Testing health endpoint..."
sleep 2
curl -s http://localhost:5000/health | python3 -m json.tool || echo "Health endpoint not responding yet"
echo ""

echo "=========================================="
echo "✅ Fix complete!"
echo "=========================================="
