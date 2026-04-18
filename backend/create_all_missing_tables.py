#!/usr/bin/env python3
"""
Create all missing wallet-related tables based on wallet_routes.py requirements
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database import get_db_connection

def check_table_exists(cursor, table_name):
    """Check if a table exists"""
    cursor.execute("""
        SELECT COUNT(*) as count
        FROM information_schema.tables 
        WHERE table_schema = DATABASE() 
        AND table_name = %s
    """, (table_name,))
    result = cursor.fetchone()
    return result['count'] > 0

def create_missing_tables():
    """Create all missing tables required by wallet routes"""
    print("=" * 80)
    print("CREATING MISSING WALLET TABLES")
    print("=" * 80)
    
    conn = get_db_connection()
    
    if not conn:
        print("❌ Database connection failed!")
        return False
    
    try:
        with conn.cursor() as cursor:
            tables_created = []
            tables_existed = []
            
            # 1. Check and create merchant_wallet_transactions
            print("\n1. Checking merchant_wallet_transactions...")
            if not check_table_exists(cursor, 'merchant_wallet_transactions'):
                print("   Creating merchant_wallet_transactions table...")
                cursor.execute("""
                    CREATE TABLE merchant_wallet_transactions (
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        merchant_id VARCHAR(50) NOT NULL,
                        txn_id VARCHAR(100) NOT NULL,
                        wallet_type ENUM('SETTLED', 'UNSETTLED') NOT NULL DEFAULT 'SETTLED',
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
                        INDEX idx_wallet_type (wallet_type),
                        INDEX idx_reference_id (reference_id)
                    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
                """)
                tables_created.append('merchant_wallet_transactions')
                print("   ✓ Created")
            else:
                tables_existed.append('merchant_wallet_transactions')
                print("   ✓ Already exists")
            
            # 2. Check and create settlement_transactions
            print("\n2. Checking settlement_transactions...")
            if not check_table_exists(cursor, 'settlement_transactions'):
                print("   Creating settlement_transactions table...")
                cursor.execute("""
                    CREATE TABLE settlement_transactions (
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        settlement_id VARCHAR(100) UNIQUE NOT NULL,
                        merchant_id VARCHAR(50) NOT NULL,
                        amount DECIMAL(15, 2) NOT NULL,
                        settled_by VARCHAR(50) NOT NULL,
                        remarks TEXT,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        INDEX idx_merchant_id (merchant_id),
                        INDEX idx_created_at (created_at),
                        FOREIGN KEY (merchant_id) REFERENCES merchants(merchant_id) ON DELETE CASCADE
                    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
                """)
                tables_created.append('settlement_transactions')
                print("   ✓ Created")
            else:
                tables_existed.append('settlement_transactions')
                print("   ✓ Already exists")
            
            # 3. Check if merchant_wallet has settled_balance and unsettled_balance columns
            print("\n3. Checking merchant_wallet columns...")
            cursor.execute("""
                SELECT COLUMN_NAME 
                FROM information_schema.COLUMNS 
                WHERE TABLE_SCHEMA = DATABASE() 
                AND TABLE_NAME = 'merchant_wallet'
            """)
            columns = [row['COLUMN_NAME'] for row in cursor.fetchall()]
            
            columns_added = []
            if 'settled_balance' not in columns:
                print("   Adding settled_balance column...")
                cursor.execute("""
                    ALTER TABLE merchant_wallet 
                    ADD COLUMN settled_balance DECIMAL(15, 2) NOT NULL DEFAULT 0.00 AFTER balance
                """)
                columns_added.append('settled_balance')
                print("   ✓ Added")
            else:
                print("   ✓ settled_balance exists")
            
            if 'unsettled_balance' not in columns:
                print("   Adding unsettled_balance column...")
                cursor.execute("""
                    ALTER TABLE merchant_wallet 
                    ADD COLUMN unsettled_balance DECIMAL(15, 2) NOT NULL DEFAULT 0.00 AFTER settled_balance
                """)
                columns_added.append('unsettled_balance')
                print("   ✓ Added")
            else:
                print("   ✓ unsettled_balance exists")
            
            # 4. Check if admin_wallet has unsettled_balance column
            print("\n4. Checking admin_wallet columns...")
            if check_table_exists(cursor, 'admin_wallet'):
                cursor.execute("""
                    SELECT COLUMN_NAME 
                    FROM information_schema.COLUMNS 
                    WHERE TABLE_SCHEMA = DATABASE() 
                    AND TABLE_NAME = 'admin_wallet'
                """)
                admin_columns = [row['COLUMN_NAME'] for row in cursor.fetchall()]
                
                if 'unsettled_balance' not in admin_columns:
                    print("   Adding unsettled_balance column to admin_wallet...")
                    cursor.execute("""
                        ALTER TABLE admin_wallet 
                        ADD COLUMN unsettled_balance DECIMAL(15, 2) NOT NULL DEFAULT 0.00 AFTER main_balance
                    """)
                    columns_added.append('admin_wallet.unsettled_balance')
                    print("   ✓ Added")
                else:
                    print("   ✓ unsettled_balance exists")
            else:
                print("   ⚠ admin_wallet table doesn't exist (will be created by database.py)")
            
            # 5. Check admin_wallet_transactions table columns
            print("\n5. Checking admin_wallet_transactions columns...")
            if check_table_exists(cursor, 'admin_wallet_transactions'):
                cursor.execute("""
                    SELECT COLUMN_NAME 
                    FROM information_schema.COLUMNS 
                    WHERE TABLE_SCHEMA = DATABASE() 
                    AND TABLE_NAME = 'admin_wallet_transactions'
                """)
                awt_columns = [row['COLUMN_NAME'] for row in cursor.fetchall()]
                
                # Check if wallet_type column exists - if it does, we need to remove it
                # because wallet_service.py doesn't use it
                if 'wallet_type' in awt_columns:
                    print("   ⚠ wallet_type column exists but is not used by wallet_service")
                    print("   Removing wallet_type column from admin_wallet_transactions...")
                    cursor.execute("""
                        ALTER TABLE admin_wallet_transactions 
                        DROP COLUMN wallet_type
                    """)
                    columns_added.append('admin_wallet_transactions.wallet_type (removed)')
                    print("   ✓ Removed")
                else:
                    print("   ✓ wallet_type doesn't exist (correct)")
                
                # Check if reference_id column exists
                if 'reference_id' not in awt_columns:
                    print("   Adding reference_id column to admin_wallet_transactions...")
                    cursor.execute("""
                        ALTER TABLE admin_wallet_transactions 
                        ADD COLUMN reference_id VARCHAR(100) AFTER description
                    """)
                    columns_added.append('admin_wallet_transactions.reference_id')
                    print("   ✓ Added")
                else:
                    print("   ✓ reference_id exists")
            else:
                print("   ⚠ admin_wallet_transactions table doesn't exist (will be created by database.py)")
            
            conn.commit()
            
            print("\n" + "=" * 80)
            print("SUMMARY")
            print("=" * 80)
            
            if tables_created:
                print(f"\n✓ Tables created: {len(tables_created)}")
                for table in tables_created:
                    print(f"  - {table}")
            
            if columns_added:
                print(f"\n✓ Columns added: {len(columns_added)}")
                for col in columns_added:
                    print(f"  - {col}")
            
            if tables_existed:
                print(f"\n✓ Tables already existed: {len(tables_existed)}")
                for table in tables_existed:
                    print(f"  - {table}")
            
            if not tables_created and not columns_added:
                print("\n✓ All required tables and columns already exist!")
            
            print("\n" + "=" * 80)
            print("✓ DATABASE SCHEMA UPDATE COMPLETE")
            print("=" * 80)
            print("\nNext steps:")
            print("1. Restart gunicorn: sudo systemctl restart gunicorn")
            print("2. Refresh the admin panel")
            
            return True
            
    except Exception as e:
        print(f"\n❌ Error creating tables: {e}")
        import traceback
        traceback.print_exc()
        conn.rollback()
        return False
    finally:
        conn.close()

if __name__ == '__main__':
    success = create_missing_tables()
    sys.exit(0 if success else 1)
