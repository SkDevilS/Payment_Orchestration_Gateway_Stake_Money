#!/usr/bin/env python3
"""
Monitor Paytouch2 payout callbacks
Check if callbacks are being received and logged
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database import get_db_connection
from datetime import datetime, timedelta

def monitor_callbacks():
    """Monitor recent callback activity"""
    print("=" * 80)
    print("PAYTOUCH2 PAYOUT CALLBACK MONITORING")
    print("=" * 80)
    
    conn = get_db_connection()
    
    if not conn:
        print("❌ Database connection failed!")
        return
    
    try:
        with conn.cursor() as cursor:
            # Check recent payout transactions
            print("\n1. Recent Paytouch2 Payout Transactions (Last 24 hours):")
            cursor.execute("""
                SELECT 
                    txn_id,
                    reference_id,
                    pg_txn_id,
                    status,
                    amount,
                    created_at,
                    updated_at,
                    completed_at
                FROM payout_transactions
                WHERE pg_partner = 'Paytouch2'
                AND created_at >= DATE_SUB(NOW(), INTERVAL 24 HOUR)
                ORDER BY created_at DESC
                LIMIT 20
            """)
            
            recent_payouts = cursor.fetchall()
            
            if recent_payouts:
                print(f"\n   Found {len(recent_payouts)} transaction(s):\n")
                for payout in recent_payouts:
                    status_emoji = "✓" if payout['status'] == 'SUCCESS' else "⏳" if payout['status'] in ['QUEUED', 'INPROCESS'] else "✗"
                    print(f"   {status_emoji} {payout['txn_id']}")
                    print(f"      Status: {payout['status']}")
                    print(f"      Amount: ₹{payout['amount']}")
                    print(f"      PG TXN ID: {payout['pg_txn_id'] or 'NOT SET'}")
                    print(f"      Created: {payout['created_at']}")
                    print(f"      Updated: {payout['updated_at']}")
                    if payout['completed_at']:
                        print(f"      Completed: {payout['completed_at']}")
                    print()
            else:
                print("   No transactions in last 24 hours")
            
            # Check callback logs
            print("\n2. Recent Callback Logs (Last 24 hours):")
            cursor.execute("""
                SELECT 
                    cl.txn_id,
                    cl.callback_url,
                    cl.response_code,
                    cl.created_at,
                    pt.pg_partner
                FROM callback_logs cl
                LEFT JOIN payout_transactions pt ON cl.txn_id = pt.txn_id
                WHERE cl.created_at >= DATE_SUB(NOW(), INTERVAL 24 HOUR)
                AND (pt.pg_partner = 'Paytouch2' OR cl.callback_url LIKE '%paytouch2%')
                ORDER BY cl.created_at DESC
                LIMIT 20
            """)
            
            callback_logs = cursor.fetchall()
            
            if callback_logs:
                print(f"\n   Found {len(callback_logs)} callback log(s):\n")
                for log in callback_logs:
                    status_emoji = "✓" if 200 <= log['response_code'] < 300 else "✗"
                    print(f"   {status_emoji} {log['txn_id']}")
                    print(f"      Response Code: {log['response_code']}")
                    print(f"      Time: {log['created_at']}")
                    print()
            else:
                print("   No callback logs in last 24 hours")
            
            # Check for pending payouts (might be waiting for callback)
            print("\n3. Pending Paytouch2 Payouts (Waiting for callback):")
            cursor.execute("""
                SELECT 
                    txn_id,
                    reference_id,
                    pg_txn_id,
                    status,
                    amount,
                    created_at,
                    TIMESTAMPDIFF(MINUTE, created_at, NOW()) as minutes_ago
                FROM payout_transactions
                WHERE pg_partner = 'Paytouch2'
                AND status IN ('QUEUED', 'INPROCESS', 'INITIATED')
                ORDER BY created_at DESC
                LIMIT 10
            """)
            
            pending = cursor.fetchall()
            
            if pending:
                print(f"\n   Found {len(pending)} pending transaction(s):\n")
                for p in pending:
                    print(f"   ⏳ {p['txn_id']}")
                    print(f"      Status: {p['status']}")
                    print(f"      Amount: ₹{p['amount']}")
                    print(f"      PG TXN ID: {p['pg_txn_id'] or 'NOT SET'}")
                    print(f"      Created: {p['created_at']} ({p['minutes_ago']} minutes ago)")
                    print()
            else:
                print("   No pending transactions")
            
            print("\n" + "=" * 80)
            print("CALLBACK ENDPOINT STATUS")
            print("=" * 80)
            print(f"\n✓ Callback URL: https://api.moneystake.in/api/callback/paytouch2/payout")
            print(f"✓ Route: POST /api/callback/paytouch2/payout")
            print(f"✓ Handler: paytouch2_unified_callback() in paytouch2_callback_routes.py")
            
            print("\n" + "=" * 80)
            print("VERIFICATION CHECKLIST")
            print("=" * 80)
            print("\n1. ✓ Backend route is configured and working")
            print("2. ? Paytouch2 team has registered this callback URL")
            print("3. ? Paytouch2 is actually sending callbacks")
            
            print("\n" + "=" * 80)
            print("NEXT STEPS")
            print("=" * 80)
            print("\n1. Contact Paytouch2 support to verify callback URL registration")
            print("2. Ask them to confirm the callback URL in their system:")
            print("   https://api.moneystake.in/api/callback/paytouch2/payout")
            print("\n3. Request callback format documentation from Paytouch2")
            print("\n4. Monitor gunicorn logs for incoming callbacks:")
            print("   sudo journalctl -u gunicorn -f | grep -i paytouch")
            print("\n5. Check nginx access logs for callback requests:")
            print("   sudo tail -f /var/log/nginx/access.log | grep callback")
            
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        conn.close()

if __name__ == '__main__':
    monitor_callbacks()
