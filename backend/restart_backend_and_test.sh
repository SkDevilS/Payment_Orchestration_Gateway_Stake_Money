#!/bin/bash

echo "🔄 Restarting Backend and Testing API Ledger..."
echo "================================================"

# Kill any existing gunicorn processes
echo "Stopping existing backend processes..."
sudo pkill -f gunicorn || echo "No gunicorn processes found"
sudo pkill -f "python.*app.py" || echo "No app.py processes found"

# Wait a moment
sleep 2

# Start the backend
echo "Starting backend..."
cd /var/www/moneystake/moneystake/backend

# Activate virtual environment and start
source /var/www/moneystake/moneystake/venv/bin/activate

# Start gunicorn in background
nohup gunicorn -c gunicorn_config.py app:app > /tmp/backend.log 2>&1 &

# Wait for startup
echo "Waiting for backend to start..."
sleep 5

# Check if it's running
if pgrep -f gunicorn > /dev/null; then
    echo "✅ Backend started successfully"
    
    # Test the API endpoint directly
    echo "Testing API Ledger endpoint..."
    curl -s -X GET "http://localhost:5000/api/api-ledger/apis?service_type=PAYIN" \
         -H "Authorization: Bearer test-token" \
         -H "Content-Type: application/json" || echo "API test failed"
    
    echo ""
    echo "Backend logs (last 20 lines):"
    tail -20 /tmp/backend.log
    
else
    echo "❌ Backend failed to start"
    echo "Error logs:"
    tail -20 /tmp/backend.log
fi

echo ""
echo "Backend restart completed."