#!/bin/bash

echo "🔄 Restarting Backend Service..."
echo "================================"

# Navigate to backend directory
cd /var/www/moneystake/moneystake/backend

# Kill existing processes
echo "Stopping existing processes..."
sudo pkill -f gunicorn
sudo pkill -f "python.*app.py"

# Wait
sleep 3

# Activate virtual environment
source /var/www/moneystake/moneystake/venv/bin/activate

# Start gunicorn
echo "Starting gunicorn..."
nohup gunicorn -c gunicorn_config.py app:app > /tmp/backend_restart.log 2>&1 &

# Wait for startup
sleep 5

# Check if it's running
if pgrep -f gunicorn > /dev/null; then
    echo "✅ Backend restarted successfully"
    echo "Process ID: $(pgrep -f gunicorn)"
else
    echo "❌ Backend failed to start"
    echo "Check logs:"
    tail -20 /tmp/backend_restart.log
fi

echo "Done."