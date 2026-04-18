#!/bin/bash

echo "🚀 Deploying PayTouch2 Status Checker"
echo "======================================"
echo ""

# Navigate to backend directory
cd /home/ubuntu/backend || exit 1

# Make scripts executable
echo "📝 Making scripts executable..."
chmod +x check_paytouch2_payout_status.py
chmod +x setup_paytouch2_status_checker_cron.sh
chmod +x test_paytouch2_status_checker.py
echo "✅ Scripts are now executable"
echo ""

# Create logs directory
echo "📁 Creating logs directory..."
mkdir -p logs
echo "✅ Logs directory created"
echo ""

# Test the script with dry run
echo "🧪 Testing script with dry run..."
echo "=================================="
python3 check_paytouch2_payout_status.py --dry-run
echo ""

# Ask if user wants to setup cron
echo ""
read -p "Do you want to setup automatic execution (cron job)? (y/n): " -n 1 -r
echo ""

if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo ""
    echo "⏰ Setting up cron job..."
    bash setup_paytouch2_status_checker_cron.sh
else
    echo ""
    echo "ℹ️  Skipping cron setup"
    echo "   You can setup later by running:"
    echo "   bash setup_paytouch2_status_checker_cron.sh"
fi

echo ""
echo "✅ Deployment Complete!"
echo ""
echo "📋 Quick Reference:"
echo "   Manual execution:  python3 check_paytouch2_payout_status.py"
echo "   Dry run:          python3 check_paytouch2_payout_status.py --dry-run"
echo "   Specific date:    python3 check_paytouch2_payout_status.py --date 2026-04-02"
echo "   Specific merchant: python3 check_paytouch2_payout_status.py --merchant-id M123"
echo "   View logs:        tail -f logs/paytouch2_status_checker.log"
echo "   Test script:      python3 test_paytouch2_status_checker.py"
echo ""
echo "📖 Full documentation: PAYTOUCH2_STATUS_CHECKER_GUIDE.md"
echo ""
