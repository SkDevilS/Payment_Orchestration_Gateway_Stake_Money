#!/usr/bin/env python3
"""
Diagnose wallet endpoint issues
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database import get_db_connection

def check_wallet_endpoint():
    """Check if wallet endpoint can fetch data"""
    print("=" * 80)
    print("WALLET ENDPOINT DIAGNOSTICS")
    print("=" * 80)
    
    # Test merchant ID from the screenshot
    test_merchant_id = "76792148"
    
    print(f"\n1. Testing database connection...")
    conn = get_db_connection()
    
    if not conn:
        print("❌ Database connection failed!")
        return
    
    print("✓ Database connected")
    
    try:
        with conn.cursor() as cursor:
            print(f"\n2. Checking if merchant {test_merchant_id} exists...")
            cursor.execute("""
                SELECT merchant_id, full_name, email, status
                FROM merchants
                WHERE merchant_id = %s
            """, (test_merchant_id,))
            
            merchant = cursor.fetchone()
            
            if merchant:
                print(f"✓ Merchant found:")
                print(f"  ID: {merchant['merchant_id']}")
                print(f"  Name: {merchant['full_name']}")
                print(f"  Email: {merchant['email']}")
                print(f"  Status: {merchant['status']}")
            else:
                print(f"❌ Merchant {test_merchant_id} not found!")
                return
            
            print(f"\n3. Checking merchant wallet...")
            cursor.execute("""
                SELECT merchant_id, balance, settled_balance, unsettled_balance, last_updated
                FROM merchant_wallet
                WHERE merchant_id = %s
            """, (test_merchant_id,))
            
            wallet = cursor.fetchone()
            
            if wallet:
                print(f"✓ Wallet found:")
                print(f"  Balance (legacy): ₹{float(wallet['balance']):.2f}")
                print(f"  Settled Balance: ₹{float(wallet['settled_balance']):.2f}")
                print(f"  Unsettled Balance: ₹{float(wallet['unsettled_balance']):.2f}")
                print(f"  Last Updated: {wallet['last_updated']}")
            else:
                print(f"⚠ No wallet found for merchant {test_merchant_id}")
                print(f"  Creating wallet entry...")
                
                cursor.execute("""
                    INSERT INTO merchant_wallet (merchant_id, balance, settled_balance, unsettled_balance)
                    VALUES (%s, 0.00, 0.00, 0.00)
                """, (test_merchant_id,))
                conn.commit()
                
                print(f"✓ Wallet created with zero balances")
            
            print(f"\n4. Testing the exact query used by the endpoint...")
            cursor.execute("""
                SELECT settled_balance, unsettled_balance, balance
                FROM merchant_wallet
                WHERE merchant_id = %s
            """, (test_merchant_id,))
            
            result = cursor.fetchone()
            
            if result:
                print(f"✓ Query successful:")
                print(f"  settled_balance: {float(result['settled_balance']):.2f}")
                print(f"  unsettled_balance: {float(result['unsettled_balance']):.2f}")
                print(f"  balance: {float(result['balance']):.2f}")
                
                # Simulate the response
                response_data = {
                    'success': True,
                    'data': {
                        'settled_balance': float(result['settled_balance']),
                        'unsettled_balance': float(result['unsettled_balance']),
                        'total_balance': float(result['balance'])
                    }
                }
                
                print(f"\n5. Expected API response:")
                import json
                print(json.dumps(response_data, indent=2))
            else:
                print(f"❌ Query returned no results!")
        
        conn.close()
        
        print("\n" + "=" * 80)
        print("DIAGNOSIS COMPLETE")
        print("=" * 80)
        
    except Exception as e:
        print(f"\n❌ Error during diagnosis: {e}")
        import traceback
        traceback.print_exc()
        conn.close()

if __name__ == '__main__':
    check_wallet_endpoint()
