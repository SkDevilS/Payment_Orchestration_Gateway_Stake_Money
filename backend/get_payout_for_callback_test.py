#!/usr/bin/env python3
"""
Get a recent payout transaction for callback testing
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database import get_db_connection
import json

def get_recent_payout():
    """Get a recent payout transaction that needs callback testing"""
    print("=" * 80)
    print("FINDING PAYOUT TRANSACTIONS FOR CALLBACK TESTING")
    print("=" * 80)
    
    conn = get_db_connection()
    
    if not conn:
        print("❌ Database connection failed!")
        return
    
    try:
        with conn.cursor() as cursor:
            # Find recent Paytouch2 payouts
            cursor.execute("""
                SELECT 
                    txn_id,
                    reference_id,
                    pg_txn_id,
                    merchant_id,
                    admin_id,
                    amount,
                    net_amount,
                    status,
                    pg_partner,
                    created_at
                FROM payout_transactions
                WHERE pg_partner = 'Paytouch2'
                ORDER BY created_at DESC
                LIMIT 10
            """)
            
            payouts = cursor.fetchall()
            
            if not payouts:
                print("\n❌ No Paytouch2 payout transactions found!")
                print("\nTry checking with different pg_partner values:")
                cursor.execute("""
                    SELECT DISTINCT pg_partner, COUNT(*) as count
                    FROM payout_transactions
                    GROUP BY pg_partner
                """)
                partners = cursor.fetchall()
                for p in partners:
                    print(f"  - {p['pg_partner']}: {p['count']} transactions")
                return
            
            print(f"\n✓ Found {len(payouts)} recent Paytouch2 payout(s):\n")
            
            for i, payout in enumerate(payouts, 1):
                print(f"{i}. Transaction ID: {payout['txn_id']}")
                print(f"   Reference ID: {payout['reference_id']}")
                print(f"   PG TXN ID: {payout['pg_txn_id'] or 'NOT SET'}")
                print(f"   Status: {payout['status']}")
                print(f"   Amount: ₹{payout['amount']}")
                print(f"   Type: {'Admin Personal' if payout['admin_id'] else 'Merchant'}")
                print(f"   Created: {payout['created_at']}")
                
                # Generate callback data for this transaction
                callback_data = {
                    'transaction_id': payout['pg_txn_id'] or f"PG_{payout['txn_id']}",
                    'external_ref': payout['reference_id'],
                    'status': 'SUCCESS',  # Change to 'FAILED' to test failure
                    'utr_no': f"UTR{payout['txn_id'][-10:]}",
                    'amount': str(payout['amount']),
                    'message': 'Transaction successful'
                }
                
                print(f"\n   📋 Callback Data for Testing:")
                print(f"   {json.dumps(callback_data, indent=6)}")
                print()
            
            print("\n" + "=" * 80)
            print("TESTING INSTRUCTIONS")
            print("=" * 80)
            print("\n1. Copy one of the callback data blocks above")
            print("2. Update paytouchcallbackcheck.py with this data")
            print("3. Run: python3 paytouchcallbackcheck.py")
            print("\nOR use curl directly:")
            
            if payouts:
                first_payout = payouts[0]
                callback_data = {
                    'transaction_id': first_payout['pg_txn_id'] or f"PG_{first_payout['txn_id']}",
                    'external_ref': first_payout['reference_id'],
                    'status': 'SUCCESS',
                    'utr_no': f"UTR{first_payout['txn_id'][-10:]}",
                    'amount': str(first_payout['amount']),
                    'message': 'Transaction successful'
                }
                
                print(f"\ncurl -X POST https://api.moneystake.in/api/callback/paytouch2/payout \\")
                print(f"  -H 'Content-Type: application/json' \\")
                print(f"  -d '{json.dumps(callback_data)}'")
            
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        conn.close()

if __name__ == '__main__':
    get_recent_payout()
