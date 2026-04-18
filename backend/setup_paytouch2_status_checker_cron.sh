#!/bin/bash

echo "🔧 Setting up PayTouch2 Status Checker Cron Job"
echo "================================================"

# Make the script executable
chmod +x /home/ubuntu/backend/check_paytouch2_payout_status.py

echo "✅ Made script executable"

# Create log directory
mkdir -p /home/ubuntu/backend/logs
echo "✅ Created logs directory"

# Create cron job entry
CRON_JOB="*/15 * * * * cd /home/ubuntu/backend && /usr/bin/python3 check_paytouch2_payout_status.py >> logs/paytouch2_status_checker.log 2>&1"

# Check if cron job already exists
if crontab -l 2>/dev/null | grep -q "check_paytouch2_payout_status.py"; then
    echo "⚠️  Cron job already exists"
    echo ""
    echo "Current cron jobs:"
    crontab -l | grep "check_paytouch2_payout_status.py"
else
    # Add cron job
    (crontab -l 2>/dev/null; echo "$CRON_JOB") | crontab -
    echo "✅ Cron job added successfully"
fi

echo ""
echo "📋 Cron Job Details:"
echo "   Schedule: Every 15 minutes"
echo "   Script: /home/ubuntu/backend/check_paytouch2_payout_status.py"
echo "   Log: /home/ubuntu/backend/logs/paytouch2_status_checker.log"
echo ""
echo "📝 To view current cron jobs:"
echo "   crontab -l"
echo ""
echo "📝 To view logs:"
echo "   tail -f /home/ubuntu/backend/logs/paytouch2_status_checker.log"
echo ""
echo "📝 To remove cron job:"
echo "   crontab -e"
echo "   (then delete the line with check_paytouch2_payout_status.py)"
echo ""
echo "📝 Manual execution:"
echo "   cd /home/ubuntu/backend"
echo "   python3 check_paytouch2_payout_status.py"
echo "   python3 check_paytouch2_payout_status.py --date 2026-04-02"
echo "   python3 check_paytouch2_payout_status.py --merchant-id M123"
echo "   python3 check_paytouch2_payout_status.py --dry-run"
echo ""
echo "✅ Setup complete!"
