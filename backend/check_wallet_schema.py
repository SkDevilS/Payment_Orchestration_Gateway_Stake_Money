#!/usr/bin/env python3
"""
Check current wallet table schema
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database import get_db_connection

def check_schema():
    """Check wallet table schema"""
    print("=" * 80)
    print("CHECKING WALLET TABLE SCHEMA")
    print("=" * 80)
    
    conn = get_db_connection()
    
    if not conn:
        print("❌ Database connection failed!")
        return
    
    try:
        with conn.cursor() as cursor:
            # Check merchant_wallet table structure
            print("\n1. Checking merchant_wallet table structure...")
            cursor.execute("DESCRIBE merchant_wallet")
            columns = cursor.fetchall()
            
            print("\nCurrent columns in merchant_wallet:")
            for col in columns:
                print(f"  - {col['Field']}: {col['Type']} (Null: {col['Null']}, Default: {col['Default']})")
            
            # Check if settled_balance and unsettled_balance exist
            column_names = [col['Field'] for col in columns]
            
            if 'settled_balance' not in column_names:
                print("\n❌ Missing column: settled_balance")
            else:
                print("\n✓ Column exists: settled_balance")
            
            if 'unsettled_balance' not in column_names:
                print("❌ Missing column: unsettled_balance")
            else:
                print("✓ Column exists: unsettled_balance")
            
            # Check if merchant_wallet_transactions table exists
            print("\n2. Checking merchant_wallet_transactions table...")
            cursor.execute("""
                SELECT COUNT(*) as count 
                FROM information_schema.tables 
                WHERE table_schema = DATABASE() 
                AND table_name = 'merchant_wallet_transactions'
            """)
            result = cursor.fetchone()
            
            if result['count'] == 0:
                print("❌ Table merchant_wallet_transactions does not exist")
            else:
                print("✓ Table merchant_wallet_transactions exists")
                cursor.execute("DESCRIBE merchant_wallet_transactions")
                txn_columns = cursor.fetchall()
                print("\nColumns in merchant_wallet_transactions:")
                for col in txn_columns:
                    print(f"  - {col['Field']}: {col['Type']}")
        
        conn.close()
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        conn.close()

if __name__ == '__main__':
    check_schema()
