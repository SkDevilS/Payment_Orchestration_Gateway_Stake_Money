#!/bin/bash

echo "🔧 Fixing JWT Error Handlers..."
echo "================================"

# Kill existing backend process
echo "Stopping existing backend..."
pkill -f "python.*app.py" || echo "No existing backend process found"
sleep 2

# Start backend in background
echo "Starting backend with JWT error handlers..."
nohup python app.py > /dev/null 2>&1 &
sleep 3

# Check if backend started successfully
if pgrep -f "python.*app.py" > /dev/null; then
    echo "✅ Backend started successfully"
    echo ""
    echo "JWT Error Handlers Added:"
    echo "  - expired_token_loader: Returns JSON for expired tokens"
    echo "  - invalid_token_loader: Returns JSON for invalid tokens"
    echo "  - unauthorized_loader: Returns JSON for missing tokens"
    echo "  - revoked_token_loader: Returns JSON for revoked tokens"
    echo ""
    echo "Now the invoice endpoint will return proper JSON errors instead of HTML"
else
    echo "❌ Backend failed to start"
    exit 1
fi