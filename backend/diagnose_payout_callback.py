#!/usr/bin/env python3
"""
Diagnose payout callback issues
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database import get_db_connection

def diagnose_payout(txn_id=None, pg_txn_id=None, reference_id=None):
    """Diagnose a specific payout transaction"""
    print("=" * 80)
    print("PAYOUT CALLBACK DIAGNOSTICS")
    print("=" * 80)
    
    if not any([txn_id, pg_txn_id, reference_id]):
        print("\n❌ Please provide at least one identifier:")
        print("   python3 diagnose_payout_callback.py <txn_id>")
        print("   OR edit the script to set pg_txn_id or reference_id")
        return
    
    conn = get_db_connection()
    if not conn:
        print("❌ Database connection failed!")
        return
    
    try:
        with conn.cursor() as cursor:
            # Find the transaction
            if txn_id:
                cursor.execute("""
                    SELECT * FROM payout_transactions WHERE txn_id = %s
                """, (txn_id,))
            elif pg_txn_id:
                cursor.execute("""
                    SELECT * FROM payout_transactions WHERE pg_txn_id = %s
                """, (pg_txn_id,))
            elif reference_id:
                cursor.execute("""
                    SELECT * FROM payout_transactions WHERE reference_id = %s
                """, (reference_id,))
            
            txn = cursor.fetchone()
            
            if not txn:
                print(f"\n❌ Transaction not found!")
                print(f"   Searched by: txn_id={txn_id}, pg_txn_id={pg_txn_id}, reference_id={reference_id}")
                return
            
            print(f"\n✓ Transaction Found:")
            print(f"  TXN ID: {txn['txn_id']}")
            print(f"  Reference ID: {txn['reference_id']}")
            print(f"  PG TXN ID: {txn['pg_txn_id']}")
            print(f"  PG Partner: {txn['pg_partner']}")
            print(f"  Status: {txn['status']}")
            print(f"  Amount: ₹{txn['amount']}")
            print(f"  Net Amount: ₹{txn['net_amount']}")
            print(f"  Charge Amount: ₹{txn['charge_amount']}")
            print(f"  UTR: {txn['utr']}")
            print(f"  Merchant ID: {txn['merchant_id']}")
            print(f"  Admin ID: {txn['admin_id']}")
            print(f"  Created: {txn['created_at']}")
            print(f"  Updated: {txn['updated_at']}")
            print(f"  Completed: {txn['completed_at']}")
            print(f"  Error: {txn['error_message']}")
            
            # Check callback logs
            print(f"\n📋 Callback Logs:")
            cursor.execute("""
                SELECT * FROM callback_logs 
                WHERE txn_id = %s 
                ORDER BY created_at DESC 
                LIMIT 5
            """, (txn['txn_id'],))
            
            logs = cursor.fetchall()
            if logs:
                for i, log in enumerate(logs, 1):
                    print(f"\n  Log #{i}:")
                    print(f"    URL: {log['callback_url']}")
                    print(f"    Response Code: {log['response_code']}")
                    print(f"    Created: {log['created_at']}")
                    print(f"    Request: {log['request_data'][:200]}...")
                    print(f"    Response: {log['response_data'][:200]}...")
            else:
                print("  No callback logs found")
            
            # Check wallet transactions
            if txn['merchant_id']:
                print(f"\n💰 Wallet Transactions:")
                cursor.execute("""
                    SELECT * FROM merchant_wallet_transactions 
                    WHERE reference_id = %s 
                    ORDER BY created_at DESC
                """, (txn['txn_id'],))
                
                wallet_txns = cursor.fetchall()
                if wallet_txns:
                    for wt in wallet_txns:
                        print(f"  - {wt['txn_type']}: ₹{wt['amount']} ({wt['description']})")
                        print(f"    Balance: ₹{wt['balance_before']} → ₹{wt['balance_after']}")
                else:
                    print("  No wallet transactions found")
                
                # Check current wallet balance
                cursor.execute("""
                    SELECT settled_balance, unsettled_balance 
                    FROM merchant_wallet 
                    WHERE merchant_id = %s
                """, (txn['merchant_id'],))
                
                wallet = cursor.fetchone()
                if wallet:
                    print(f"\n  Current Wallet Balance:")
                    print(f"    Settled: ₹{wallet['settled_balance']}")
                    print(f"    Unsettled: ₹{wallet['unsettled_balance']}")
            
            print("\n" + "=" * 80)
            print("CALLBACK ENDPOINT INFO")
            print("=" * 80)
            print(f"URL: POST /api/callback/paytouch2/payout")
            print(f"\nExpected callback format:")
            print(f"{{")
            print(f"  'transaction_id': '{txn['pg_txn_id'] or 'PG_TXN_ID'}',")
            print(f"  'external_ref': '{txn['reference_id']}',")
            print(f"  'status': 'SUCCESS|FAILED|PENDING|PROCESSING',")
            print(f"  'utr_no': 'UTR_NUMBER',")
            print(f"  'amount': '{txn['amount']}',")
            print(f"  'message': 'Status message'")
            print(f"}}")
            
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        conn.close()

if __name__ == '__main__':
    # Get txn_id from command line or set it here
    txn_id = sys.argv[1] if len(sys.argv) > 1 else None
    
    # OR set specific identifiers here:
    # txn_id = "TXN123456"
    # pg_txn_id = "PG_TXN_123"
    # reference_id = "REF_123"
    
    diagnose_payout(txn_id=txn_id)
