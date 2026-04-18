#!/usr/bin/env python3
"""
Add callback_url column to payout_transactions table
This allows merchants to provide a transaction-specific callback URL for direct payouts
"""

import pymysql
from database import get_db_connection

def add_callback_url_column():
    """Add callback_url column to payout_transactions table"""
    
    print("=" * 80)
    print("Adding callback_url column to payout_transactions table")
    print("=" * 80)
    
    conn = get_db_connection()
    if not conn:
        print("❌ Database connection failed")
        return False
    
    try:
        with conn.cursor() as cursor:
            # Check if callback_url column already exists
            print("\n1. Checking if callback_url column exists...")
            cursor.execute("""
                SELECT COUNT(*) as count
                FROM information_schema.COLUMNS
                WHERE TABLE_SCHEMA = DATABASE()
                AND TABLE_NAME = 'payout_transactions'
                AND COLUMN_NAME = 'callback_url'
            """)
            result = cursor.fetchone()
            
            if result['count'] == 0:
                print("   Column does not exist, adding it...")
                cursor.execute("""
                    ALTER TABLE payout_transactions
                    ADD COLUMN callback_url VARCHAR(500) NULL AFTER purpose
                """)
                print("✅ callback_url column added")
            else:
                print("✅ callback_url column already exists, skipping")
            
            # Check if index exists
            print("\n2. Checking if index on callback_url exists...")
            cursor.execute("""
                SELECT COUNT(*) as count
                FROM information_schema.STATISTICS
                WHERE TABLE_SCHEMA = DATABASE()
                AND TABLE_NAME = 'payout_transactions'
                AND INDEX_NAME = 'idx_callback_url'
            """)
            result = cursor.fetchone()
            
            if result['count'] == 0:
                print("   Index does not exist, adding it...")
                cursor.execute("""
                    ALTER TABLE payout_transactions
                    ADD INDEX idx_callback_url (callback_url)
                """)
                print("✅ Index on callback_url added")
            else:
                print("✅ Index on callback_url already exists, skipping")
            
            conn.commit()
            
            # Verify the changes
            print("\n3. Verifying changes...")
            cursor.execute("""
                SHOW COLUMNS FROM payout_transactions LIKE 'callback_url'
            """)
            column = cursor.fetchone()
            
            if column:
                print(f"✅ Column verified: {column['Field']} - Type: {column['Type']}, Null: {column['Null']}")
            else:
                print("❌ Column not found after creation")
                return False
            
            # Check index
            cursor.execute("""
                SHOW INDEX FROM payout_transactions WHERE Key_name = 'idx_callback_url'
            """)
            index = cursor.fetchone()
            
            if index:
                print(f"✅ Index verified: {index['Key_name']} on column {index['Column_name']}")
            else:
                print("⚠️  Index not found (may already exist with different name)")
            
            print("\n" + "=" * 80)
            print("✅ Migration completed successfully")
            print("=" * 80)
            
            return True
            
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        conn.rollback()
        return False
        
    finally:
        conn.close()

if __name__ == '__main__':
    add_callback_url_column()
