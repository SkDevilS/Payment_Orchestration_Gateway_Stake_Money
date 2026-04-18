#!/usr/bin/env python3
"""
Create merchant_wallet_transactions table
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database import get_db_connection

def create_merchant_wallet_transactions_table():
    """Create the merchant_wallet_transactions table"""
    print("=" * 80)
    print("CREATING MERCHANT_WALLET_TRANSACTIONS TABLE")
    print("=" * 80)
    
    conn = get_db_connection()
    
    if not conn:
        print("❌ Database connection failed!")
        return False
    
    try:
        with conn.cursor() as cursor:
            print("\n1. Checking if table already exists...")
            cursor.execute("""
                SELECT COUNT(*) as count
                FROM information_schema.tables 
                WHERE table_schema = DATABASE() 
                AND table_name = 'merchant_wallet_transactions'
            """)
            
            result = cursor.fetchone()
            
            if result['count'] > 0:
                print("⚠ Table merchant_wallet_transactions already exists!")
                return True
            
            print("✓ Table does not exist, creating now...")
            
            print("\n2. Creating merchant_wallet_transactions table...")
            cursor.execute("""
                CREATE TABLE merchant_wallet_transactions (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    merchant_id VARCHAR(50) NOT NULL,
                    txn_id VARCHAR(100) NOT NULL,
                    wallet_type ENUM('SETTLED', 'UNSETTLED') NOT NULL,
                    txn_type ENUM('CREDIT', 'DEBIT') NOT NULL,
                    amount DECIMAL(15, 2) NOT NULL,
                    balance_before DECIMAL(15, 2) NOT NULL,
                    balance_after DECIMAL(15, 2) NOT NULL,
                    description TEXT,
                    reference_id VARCHAR(100),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    INDEX idx_merchant_id (merchant_id),
                    INDEX idx_txn_id (txn_id),
                    INDEX idx_created_at (created_at),
                    INDEX idx_wallet_type (wallet_type)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
            """)
            
            conn.commit()
            print("✓ Table created successfully!")
            
            print("\n3. Verifying table structure...")
            cursor.execute("""
                DESCRIBE merchant_wallet_transactions
            """)
            
            columns = cursor.fetchall()
            print("\nTable columns:")
            for col in columns:
                print(f"  - {col['Field']}: {col['Type']} (Null: {col['Null']}, Default: {col['Default']})")
            
            print("\n" + "=" * 80)
            print("✓ TABLE CREATED SUCCESSFULLY")
            print("=" * 80)
            
            return True
            
    except Exception as e:
        print(f"\n❌ Error creating table: {e}")
        import traceback
        traceback.print_exc()
        conn.rollback()
        return False
    finally:
        conn.close()

if __name__ == '__main__':
    success = create_merchant_wallet_transactions_table()
    sys.exit(0 if success else 1)
