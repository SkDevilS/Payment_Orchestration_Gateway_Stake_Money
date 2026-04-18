#!/bin/bash

# Manual Reconciliation Feature Deployment Script
# This script deploys the manual reconciliation feature to the backend

echo "=========================================="
echo "Manual Reconciliation Feature Deployment"
echo "=========================================="
echo ""

# Check if running as root or with sudo
if [ "$EUID" -ne 0 ]; then 
    echo "⚠️  This script should be run with sudo"
    echo "Usage: sudo bash deploy_manual_reconciliation.sh"
    exit 1
fi

# Set working directory
BACKEND_DIR="/home/ubuntu/backend"
cd "$BACKEND_DIR" || exit 1

echo "📁 Working directory: $BACKEND_DIR"
echo ""

# Backup existing files
echo "📦 Creating backup..."
BACKUP_DIR="/home/ubuntu/backups/manual_reconciliation_$(date +%Y%m%d_%H%M%S)"
mkdir -p "$BACKUP_DIR"
cp app.py "$BACKUP_DIR/" 2>/dev/null || true
echo "✅ Backup created at: $BACKUP_DIR"
echo ""

# Check if reconciliation_routes.py exists
if [ ! -f "reconciliation_routes.py" ]; then
    echo "❌ Error: reconciliation_routes.py not found"
    echo "Please ensure the file is uploaded to $BACKEND_DIR"
    exit 1
fi

echo "✅ reconciliation_routes.py found"
echo ""

# Restart the application
echo "🔄 Restarting application..."
systemctl restart moneystake-backend

# Wait for service to start
echo "⏳ Waiting for service to start..."
sleep 5

# Check service status
if systemctl is-active --quiet moneystake-backend; then
    echo "✅ Service restarted successfully"
else
    echo "❌ Service failed to start"
    echo "Checking logs..."
    journalctl -u moneystake-backend -n 50 --no-pager
    exit 1
fi

echo ""
echo "=========================================="
echo "✅ Deployment Complete!"
echo "=========================================="
echo ""
echo "Manual Reconciliation feature is now available at:"
echo "  - Frontend: /transactions/manual-reconciliation"
echo "  - API: /api/reconciliation/transactions"
echo "  - API: /api/reconciliation/bulk-process-failed"
echo ""
echo "To view logs:"
echo "  sudo journalctl -u moneystake-backend -f"
echo ""
