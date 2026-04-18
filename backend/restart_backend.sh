#!/bin/bash
# Restart backend service

echo "=========================================="
echo "RESTARTING BACKEND SERVICE"
echo "=========================================="

# Stop the service
echo "Stopping backend service..."
sudo systemctl stop moneystake-backend

# Wait a moment
sleep 2

# Start the service
echo "Starting backend service..."
sudo systemctl start moneystake-backend

# Wait for service to start
sleep 3

# Check status
echo ""
echo "Service status:"
sudo systemctl status moneystake-backend --no-pager -l

echo ""
echo "=========================================="
echo "Backend service restarted!"
echo "=========================================="
