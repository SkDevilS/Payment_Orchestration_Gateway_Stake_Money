#!/usr/bin/env python3
"""
Add settled_balance and unsettled_balance columns to merchant_wallet table
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database import get_db_connection

def fix_wallet_columns():
    """Add missing columns to merchant_wallet table"""
    print("=" * 80)
    print("FIXING MERCHANT WALLET TABLE")
    print("=" * 80)
    
    conn = get_db_connection()
    
    if not conn:
        print("❌ Database connection failed!")
        return
    
    try:
        with conn.cursor() as cursor:
            print("\n1. Checking current table structure...")
            cursor.execute("""
                DESCRIBE merchant_wallet
            """)
            
            columns = cursor.fetchall()
            column_names = [col['Field'] for col in columns]
            
            print(f"Current columns: {', '.join(column_names)}")
            
            # Check if columns exist
            has_settled = 'settled_balance' in column_names
            has_unsettled = 'unsettled_balance' in column_names
            
            if has_settled and has_unsettled:
                print("\n✓ Both columns already exist!")
                return
            
            print("\n2. Adding missing columns...")
            
            if not has_settled:
                print("  Adding settled_balance column...")
                cursor.execute("""
                    ALTER TABLE merchant_wallet
                    ADD COLUMN settled_balance DECIMAL(15, 2) DEFAULT 0.00 AFTER balance
                """)
                print("  ✓ settled_balance added")
            
            if not has_unsettled:
                print("  Adding unsettled_balance column...")
                cursor.execute("""
                    ALTER TABLE merchant_wallet
                    ADD COLUMN unsettled_balance DECIMAL(15, 2) DEFAULT 0.00 AFTER settled_balance
                """)
                print("  ✓ unsettled_balance added")
            
            conn.commit()
            
            print("\n3. Verifying new structure...")
            cursor.execute("""
                DESCRIBE merchant_wallet
            """)
            
            columns = cursor.fetchall()
            print("\nUpdated table structure:")
            for col in columns:
                print(f"  {col['Field']}: {col['Type']} (Default: {col['Default']})")
            
            print("\n4. Checking existing wallet records...")
            cursor.execute("""
                SELECT COUNT(*) as count FROM merchant_wallet
            """)
            
            result = cursor.fetchone()
            wallet_count = result['count']
            
            print(f"  Total wallets: {wallet_count}")
            
            if wallet_count > 0:
                print("\n5. Sample wallet data:")
                cursor.execute("""
                    SELECT merchant_id, balance, settled_balance, unsettled_balance
                    FROM merchant_wallet
                    LIMIT 5
                """)
                
                wallets = cursor.fetchall()
                for wallet in wallets:
                    print(f"  {wallet['merchant_id']}: balance={wallet['balance']}, settled={wallet['settled_balance']}, unsettled={wallet['unsettled_balance']}")
        
        conn.close()
        
        print("\n" + "=" * 80)
        print("✓ WALLET TABLE FIXED SUCCESSFULLY")
        print("=" * 80)
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        conn.rollback()
        conn.close()

if __name__ == '__main__':
    fix_wallet_columns()
