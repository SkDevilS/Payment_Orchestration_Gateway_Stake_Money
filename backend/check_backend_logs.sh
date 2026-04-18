#!/bin/bash
# Check backend logs for errors related to invoice endpoint

echo "================================================================================"
echo "BACKEND LOGS CHECKER"
echo "================================================================================"

echo ""
echo "1. Checking systemd service status..."
echo "--------------------------------------------------------------------------------"
sudo systemctl status moneystake-api.service --no-pager -l | head -30

echo ""
echo "2. Recent backend logs (last 50 lines)..."
echo "--------------------------------------------------------------------------------"
sudo journalctl -u moneystake-api.service -n 50 --no-pager

echo ""
echo "3. Searching for invoice-related errors..."
echo "--------------------------------------------------------------------------------"
sudo journalctl -u moneystake-api.service --no-pager | grep -i "invoice" | tail -20

echo ""
echo "4. Searching for 400 errors..."
echo "--------------------------------------------------------------------------------"
sudo journalctl -u moneystake-api.service --no-pager | grep -i "400" | tail -20

echo ""
echo "5. Checking nginx error logs..."
echo "--------------------------------------------------------------------------------"
sudo tail -50 /var/log/nginx/api.moneystake.in.error.log

echo ""
echo "6. Checking nginx access logs for invoice requests..."
echo "--------------------------------------------------------------------------------"
sudo grep "create-invoice" /var/log/nginx/api.moneystake.in.access.log | tail -20

echo ""
echo "================================================================================"
