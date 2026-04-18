#!/bin/bash

echo "🚀 Deploying API Ledger Fix..."
echo "=============================="

cd /var/www/moneystake/moneystake/backend

# Step 1: Clear Python cache
echo "Step 1: Clearing Python cache..."
find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
find . -type f -name "*.pyc" -delete 2>/dev/null || true
echo "✅ Cache cleared"

# Step 2: Verify the fix
echo ""
echo "Step 2: Verifying the fix..."
if grep -q 'f"""' api_ledger_routes.py; then
    echo "❌ ERROR: Found f-string usage in api_ledger_routes.py"
    echo "The file still has the problematic f-string pattern"
    exit 1
else
    echo "✅ No f-string usage found"
fi

if grep -q '\.format(' api_ledger_routes.py; then
    echo "✅ Found .format() usage (correct)"
else
    echo "❌ ERROR: No .format() usage found"
    exit 1
fi

# Step 3: Run test
echo ""
echo "Step 3: Running test..."
source /var/www/moneystake/moneystake/venv/bin/activate
python3 test_api_ledger_simplified.py
if [ $? -ne 0 ]; then
    echo "❌ Test failed"
    exit 1
fi

# Step 4: Restart backend
echo ""
echo "Step 4: Restarting backend..."
sudo pkill -f gunicorn
sudo pkill -f "python.*app.py"
sleep 3

nohup gunicorn -c gunicorn_config.py app:app > /tmp/backend_deploy.log 2>&1 &
sleep 5

if pgrep -f gunicorn > /dev/null; then
    echo "✅ Backend restarted successfully"
    echo "Process ID: $(pgrep -f gunicorn)"
else
    echo "❌ Backend failed to start"
    echo "Check logs:"
    tail -20 /tmp/backend_deploy.log
    exit 1
fi

echo ""
echo "🎉 Deployment completed successfully!"
echo ""
echo "Next steps:"
echo "1. Test the API Ledger in the admin panel"
echo "2. Verify all APIs are showing with original names"
echo "3. Check that stats are loading without errors"