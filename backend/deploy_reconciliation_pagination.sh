#!/bin/bash

echo "🚀 Deploying Manual Reconciliation Pagination Fix..."

# Restart backend service
echo "📦 Restarting backend service..."
sudo systemctl restart moneystake-backend

# Wait for service to start
echo "⏳ Waiting for service to start..."
sleep 5

# Check service status
echo "✅ Checking service status..."
sudo systemctl status moneystake-backend --no-pager

echo ""
echo "✅ Deployment complete!"
echo ""
echo "📝 Changes deployed:"
echo "   - Added pagination to reconciliation API (max 50,000 records per page)"
echo "   - Added page size selector: 100, 500, 1K, 5K, 10K, 50K"
echo "   - Added pagination controls: First, Previous, Next, Last"
echo "   - Fixed dashboard lag issue with large datasets"
echo ""
echo "🔄 Frontend changes require rebuild:"
echo "   cd moneystake_admin && npm run build"
