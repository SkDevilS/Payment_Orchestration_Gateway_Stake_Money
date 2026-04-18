#!/usr/bin/env python3
"""
Check if callback_url is stored in payin_transactions
"""

import sys
sys.path.insert(0, '.')

from database import get_db_connection

def check_callback_urls():
    """Check callback URLs in database"""
    
    conn = get_db_connection()
    if not conn:
        print("❌ Database connection failed")
        return
    
    try:
        with conn.cursor() as cursor:
            # Get recent Paytouchpayin transactions
            cursor.execute("""
                SELECT txn_id, merchant_id, order_id, callback_url, status, created_at
                FROM payin_transactions
                WHERE pg_partner = 'paytouchpayin'
                ORDER BY created_at DESC
                LIMIT 10
            """)
            
            transactions = cursor.fetchall()
            
            print("=" * 80)
            print("RECENT PAYTOUCHPAYIN TRANSACTIONS")
            print("=" * 80)
            
            if not transactions:
                print("No Paytouchpayin transactions found")
                return
            
            for txn in transactions:
                print(f"\nTransaction ID: {txn['txn_id']}")
                print(f"  Merchant: {txn['merchant_id']}")
                print(f"  Order ID: {txn['order_id']}")
                print(f"  Status: {txn['status']}")
                print(f"  Callback URL: {txn['callback_url'] if txn['callback_url'] else 'NOT SET'}")
                print(f"  Created: {txn['created_at']}")
            
            print("\n" + "=" * 80)
            print("CHECKING MERCHANT CALLBACK CONFIGURATION")
            print("=" * 80)
            
            # Get unique merchant IDs
            merchant_ids = list(set([txn['merchant_id'] for txn in transactions]))
            
            for merchant_id in merchant_ids:
                cursor.execute("""
                    SELECT payin_callback_url FROM merchant_callbacks
                    WHERE merchant_id = %s
                """, (merchant_id,))
                
                callback_config = cursor.fetchone()
                
                print(f"\nMerchant: {merchant_id}")
                if callback_config:
                    print(f"  Payin Callback URL: {callback_config['payin_callback_url'] if callback_config.get('payin_callback_url') else 'NOT SET'}")
                else:
                    print(f"  No callback configuration found in merchant_callbacks table")
            
    finally:
        conn.close()

if __name__ == "__main__":
    check_callback_urls()
