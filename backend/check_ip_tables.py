#!/usr/bin/env python3
"""
Check which IP security table exists
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database import get_db_connection

def check_ip_tables():
    """Check which IP security table exists"""
    print("=" * 80)
    print("CHECKING IP SECURITY TABLES")
    print("=" * 80)
    
    conn = get_db_connection()
    
    if not conn:
        print("❌ Database connection failed!")
        return
    
    try:
        with conn.cursor() as cursor:
            # Check for merchant_ip_whitelist
            cursor.execute("""
                SELECT COUNT(*) as count
                FROM information_schema.tables 
                WHERE table_schema = DATABASE() 
                AND table_name = 'merchant_ip_whitelist'
            """)
            whitelist_exists = cursor.fetchone()['count'] > 0
            
            # Check for merchant_ip_security
            cursor.execute("""
                SELECT COUNT(*) as count
                FROM information_schema.tables 
                WHERE table_schema = DATABASE() 
                AND table_name = 'merchant_ip_security'
            """)
            security_exists = cursor.fetchone()['count'] > 0
            
            # Check for ip_security_logs
            cursor.execute("""
                SELECT COUNT(*) as count
                FROM information_schema.tables 
                WHERE table_schema = DATABASE() 
                AND table_name = 'ip_security_logs'
            """)
            logs_exists = cursor.fetchone()['count'] > 0
            
            print("\nTable Status:")
            print(f"  merchant_ip_whitelist: {'✓ EXISTS' if whitelist_exists else '✗ MISSING'}")
            print(f"  merchant_ip_security: {'✓ EXISTS' if security_exists else '✗ MISSING'}")
            print(f"  ip_security_logs: {'✓ EXISTS' if logs_exists else '✗ MISSING'}")
            
            if whitelist_exists:
                cursor.execute("DESCRIBE merchant_ip_whitelist")
                print("\nmerchant_ip_whitelist columns:")
                for col in cursor.fetchall():
                    print(f"  - {col['Field']}: {col['Type']}")
            
            if security_exists:
                cursor.execute("DESCRIBE merchant_ip_security")
                print("\nmerchant_ip_security columns:")
                for col in cursor.fetchall():
                    print(f"  - {col['Field']}: {col['Type']}")
        
        conn.close()
        
        print("\n" + "=" * 80)
        print("RECOMMENDATION")
        print("=" * 80)
        
        if security_exists and not whitelist_exists:
            print("✓ Use merchant_ip_security table (already exists)")
        elif whitelist_exists and not security_exists:
            print("✓ Rename merchant_ip_whitelist to merchant_ip_security")
            print("  OR update ip_security_routes.py to use merchant_ip_whitelist")
        elif whitelist_exists and security_exists:
            print("⚠ Both tables exist - need to consolidate")
        else:
            print("✗ Neither table exists - need to create merchant_ip_security")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        conn.close()

if __name__ == '__main__':
    check_ip_tables()
