#!/usr/bin/env python3
"""
Verify IP security tables are fixed
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database import get_db_connection

def verify_fix():
    """Verify the IP security tables are properly configured"""
    print("=" * 80)
    print("VERIFYING IP SECURITY TABLES")
    print("=" * 80)
    
    conn = get_db_connection()
    
    if not conn:
        print("❌ Database connection failed!")
        return False
    
    try:
        with conn.cursor() as cursor:
            # Check merchant_ip_security table
            cursor.execute("""
                SELECT COUNT(*) as count
                FROM information_schema.tables 
                WHERE table_schema = DATABASE() 
                AND table_name = 'merchant_ip_security'
            """)
            
            if cursor.fetchone()['count'] == 0:
                print("\n❌ merchant_ip_security table does NOT exist!")
                return False
            
            print("\n✓ merchant_ip_security table exists")
            
            # Check columns
            cursor.execute("""
                SELECT COLUMN_NAME 
                FROM information_schema.COLUMNS 
                WHERE TABLE_SCHEMA = DATABASE() 
                AND TABLE_NAME = 'merchant_ip_security'
            """)
            columns = [row['COLUMN_NAME'] for row in cursor.fetchall()]
            
            print("\nColumns in merchant_ip_security:")
            for col in columns:
                print(f"  - {col}")
            
            required_columns = ['id', 'merchant_id', 'ip_address', 'is_active', 'description', 'created_at', 'updated_at']
            missing_columns = [col for col in required_columns if col not in columns]
            
            if missing_columns:
                print(f"\n❌ Missing columns: {', '.join(missing_columns)}")
                return False
            
            print("\n✓ All required columns exist")
            
            # Check ip_security_logs table
            cursor.execute("""
                SELECT COUNT(*) as count
                FROM information_schema.tables 
                WHERE table_schema = DATABASE() 
                AND table_name = 'ip_security_logs'
            """)
            
            if cursor.fetchone()['count'] == 0:
                print("\n❌ ip_security_logs table does NOT exist!")
                return False
            
            print("✓ ip_security_logs table exists")
            
            print("\n" + "=" * 80)
            print("✓ ALL CHECKS PASSED")
            print("=" * 80)
            return True
            
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        conn.close()

if __name__ == '__main__':
    success = verify_fix()
    if not success:
        print("\n⚠ Run: python3 fix_ip_security_tables.py")
    sys.exit(0 if success else 1)
