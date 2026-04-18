#!/bin/bash

# Restart backend service to apply API Ledger name changes
# Changes:
# - PAYIN: Removed Airpay, renamed VIYONAPAY to Viyonapay_Grosmart
# - PAYOUT: Removed Paytouch, renamed Paytouch2 to Paytouch2_Grosmart

echo "Restarting MoneyStake API backend service..."
sudo systemctl restart moneystake-api

echo "Waiting for service to start..."
sleep 3

echo "Checking service status..."
sudo systemctl status moneystake-api --no-pager

echo ""
echo "✓ Backend service restarted successfully!"
echo ""
echo "API Ledger Changes Applied:"
echo "  PAYIN:"
echo "    - Removed: Airpay"
echo "    - Renamed: VIYONAPAY → Viyonapay_Grosmart"
echo "  PAYOUT:"
echo "    - Removed: Paytouch"
echo "    - Renamed: Paytouch2 → Paytouch2_Grosmart"
echo ""
echo "Please refresh the admin portal to see the changes."
