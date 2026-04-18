#!/usr/bin/env python3
"""
Check callback logs to see if callbacks were sent
"""

import sys
sys.path.insert(0, '.')

from database import get_db_connection
import json

def check_callback_logs():
    """Check callback logs for Paytouchpayin transactions"""
    
    conn = get_db_connection()
    if not conn:
        print("❌ Database connection failed")
        return
    
    try:
        with conn.cursor() as cursor:
            # Check for specific transaction
            txn_id = "PTPIN17745546052140"
            
            print("=" * 80)
            print(f"CHECKING CALLBACK LOGS FOR: {txn_id}")
            print("=" * 80)
            
            cursor.execute("""
                SELECT * FROM callback_logs
                WHERE txn_id = %s
                ORDER BY created_at DESC
            """, (txn_id,))
            
            logs = cursor.fetchall()
            
            if not logs:
                print(f"\n❌ No callback logs found for transaction: {txn_id}")
                print("\nThis means the callback forwarding code did NOT execute!")
                print("\nPossible reasons:")
                print("1. The callback handler returned early (duplicate check)")
                print("2. The callback_url was empty when checked")
                print("3. An exception occurred before reaching the forwarding code")
            else:
                print(f"\n✅ Found {len(logs)} callback log(s)")
                
                for i, log in enumerate(logs, 1):
                    print(f"\n--- Callback Attempt #{i} ---")
                    print(f"Callback URL: {log['callback_url']}")
                    print(f"Response Code: {log['response_code']}")
                    print(f"Created At: {log['created_at']}")
                    
                    if log.get('request_data'):
                        try:
                            request_data = json.loads(log['request_data'])
                            print(f"\nRequest Data:")
                            print(json.dumps(request_data, indent=2))
                        except:
                            print(f"\nRequest Data (raw): {log['request_data'][:200]}")
                    
                    if log.get('response_data'):
                        print(f"\nResponse Data: {log['response_data'][:500]}")
            
            # Also check recent callback logs for this merchant
            print("\n" + "=" * 80)
            print("RECENT CALLBACK LOGS FOR MERCHANT 7679022140")
            print("=" * 80)
            
            cursor.execute("""
                SELECT txn_id, callback_url, response_code, created_at
                FROM callback_logs
                WHERE merchant_id = '7679022140'
                ORDER BY created_at DESC
                LIMIT 10
            """)
            
            recent_logs = cursor.fetchall()
            
            if not recent_logs:
                print("\n❌ No callback logs found for this merchant")
            else:
                print(f"\n✅ Found {len(recent_logs)} recent callback log(s)")
                for log in recent_logs:
                    print(f"\n  TXN: {log['txn_id']}")
                    print(f"  URL: {log['callback_url']}")
                    print(f"  Response: {log['response_code']}")
                    print(f"  Time: {log['created_at']}")
            
    finally:
        conn.close()

if __name__ == "__main__":
    check_callback_logs()
