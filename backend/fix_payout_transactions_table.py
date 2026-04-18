#!/usr/bin/env python3
"""
Fix payout_transactions table - add missing admin_id column
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database import get_db_connection

def fix_payout_table():
    """Add admin_id column to payout_transactions table"""
    print("=" * 80)
    print("FIXING PAYOUT_TRANSACTIONS TABLE")
    print("=" * 80)
    
    conn = get_db_connection()
    
    if not conn:
        print("❌ Database connection failed!")
        return False
    
    try:
        with conn.cursor() as cursor:
            # Check current columns
            cursor.execute("""
                SELECT COLUMN_NAME 
                FROM information_schema.COLUMNS 
                WHERE TABLE_SCHEMA = DATABASE() 
                AND TABLE_NAME = 'payout_transactions'
            """)
            columns = [row['COLUMN_NAME'] for row in cursor.fetchall()]
            
            print("\n1. Current columns in payout_transactions:")
            for col in columns:
                print(f"   - {col}")
            
            # Add admin_id column if missing
            if 'admin_id' not in columns:
                print("\n2. Adding admin_id column...")
                cursor.execute("""
                    ALTER TABLE payout_transactions 
                    ADD COLUMN admin_id VARCHAR(50) AFTER merchant_id
                """)
                print("   ✓ Added admin_id column")
            else:
                print("\n2. ✓ admin_id column already exists")
            
            # Add index on admin_id if it doesn't exist
            cursor.execute("""
                SELECT COUNT(*) as count
                FROM information_schema.STATISTICS
                WHERE TABLE_SCHEMA = DATABASE()
                AND TABLE_NAME = 'payout_transactions'
                AND INDEX_NAME = 'idx_admin_id'
            """)
            
            if cursor.fetchone()['count'] == 0:
                print("\n3. Adding index on admin_id...")
                cursor.execute("""
                    ALTER TABLE payout_transactions 
                    ADD INDEX idx_admin_id (admin_id)
                """)
                print("   ✓ Added index")
            else:
                print("\n3. ✓ Index on admin_id already exists")
            
            conn.commit()
            
            # Verify the changes
            print("\n4. Verifying changes...")
            cursor.execute("DESCRIBE payout_transactions")
            print("\n   Updated table structure:")
            for col in cursor.fetchall():
                if col['Field'] in ['merchant_id', 'admin_id']:
                    print(f"   - {col['Field']}: {col['Type']} (Null: {col['Null']})")
            
            print("\n" + "=" * 80)
            print("✓ PAYOUT_TRANSACTIONS TABLE FIXED")
            print("=" * 80)
            print("\nNext steps:")
            print("1. Restart gunicorn: sudo systemctl restart gunicorn")
            print("2. Test the payout callback again")
            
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
    success = fix_payout_table()
    sys.exit(0 if success else 1)
