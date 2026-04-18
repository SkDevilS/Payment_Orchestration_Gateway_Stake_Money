#!/usr/bin/env python3
"""
Fix payout_transactions foreign key constraint for admin personal payouts

The issue: payout_transactions has a foreign key constraint on merchant_id
that requires it to reference merchants table. But admin personal payouts
don't have a merchant_id - they only have admin_id.

Solution: Drop the foreign key constraint and recreate it with ON DELETE CASCADE
to allow NULL merchant_id for admin payouts.
"""

import pymysql
import os
from dotenv import load_dotenv

load_dotenv()

def get_db_connection():
    return pymysql.connect(
        host=os.getenv('DB_HOST'),
        user=os.getenv('DB_USER'),
        password=os.getenv('DB_PASSWORD'),
        database=os.getenv('DB_NAME'),
        cursorclass=pymysql.cursors.DictCursor
    )

def fix_foreign_key_constraint():
    """Drop and recreate foreign key to allow NULL merchant_id"""
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            print("🔧 Fixing payout_transactions foreign key constraint...")
            print("=" * 60)
            
            # Check if foreign key exists
            cursor.execute("""
                SELECT CONSTRAINT_NAME 
                FROM information_schema.TABLE_CONSTRAINTS 
                WHERE TABLE_SCHEMA = %s 
                AND TABLE_NAME = 'payout_transactions' 
                AND CONSTRAINT_TYPE = 'FOREIGN KEY'
                AND CONSTRAINT_NAME LIKE 'payout_transactions_ibfk%%'
            """, (os.getenv('DB_NAME'),))
            
            fk_constraints = cursor.fetchall()
            
            if fk_constraints:
                print(f"\n✓ Found {len(fk_constraints)} foreign key constraint(s)")
                for fk in fk_constraints:
                    constraint_name = fk['CONSTRAINT_NAME']
                    print(f"  - {constraint_name}")
                    
                    # Drop the foreign key constraint
                    print(f"\n🗑️  Dropping constraint: {constraint_name}")
                    cursor.execute(f"""
                        ALTER TABLE payout_transactions 
                        DROP FOREIGN KEY {constraint_name}
                    """)
                    print(f"✓ Dropped {constraint_name}")
            else:
                print("\n⚠️  No foreign key constraints found")
            
            # Ensure merchant_id column allows NULL
            print("\n📝 Ensuring merchant_id column allows NULL...")
            cursor.execute("""
                ALTER TABLE payout_transactions 
                MODIFY COLUMN merchant_id VARCHAR(50) DEFAULT NULL
            """)
            print("✓ merchant_id column now allows NULL")
            
            # Add back the foreign key constraint with proper NULL handling
            print("\n➕ Adding back foreign key constraint with NULL support...")
            cursor.execute("""
                ALTER TABLE payout_transactions 
                ADD CONSTRAINT fk_payout_merchant 
                FOREIGN KEY (merchant_id) 
                REFERENCES merchants(merchant_id) 
                ON DELETE CASCADE
            """)
            print("✓ Foreign key constraint added with NULL support")
            
            conn.commit()
            
            print("\n" + "=" * 60)
            print("✅ Foreign key constraint fixed successfully!")
            print("\nNow admin personal payouts can have NULL merchant_id")
            print("while merchant payouts still maintain referential integrity.")
            
            return True
            
    except Exception as e:
        print(f"\n❌ Error: {e}")
        conn.rollback()
        return False
    finally:
        conn.close()

if __name__ == '__main__':
    print("🔧 Fixing payout_transactions Foreign Key Constraint\n")
    success = fix_foreign_key_constraint()
    
    if success:
        print("\n✅ Fix completed successfully!")
    else:
        print("\n❌ Fix failed!")
