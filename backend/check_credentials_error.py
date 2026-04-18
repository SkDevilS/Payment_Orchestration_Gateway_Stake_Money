#!/usr/bin/env python3
"""
Check credentials endpoint error
"""
import sys
import pymysql
from database import get_db_connection

def check_credentials_endpoint():
    """Check what's causing the credentials endpoint to fail"""
    
    print("=" * 60)
    print("CREDENTIALS ENDPOINT DIAGNOSTIC")
    print("=" * 60)
    
    # Test merchant ID (you can change this)
    test_merchant_id = "7679022140"
    
    conn = get_db_connection()
    if not conn:
        print("❌ Database connection failed!")
        return
    
    try:
        with conn.cursor() as cursor:
            # Check if merchant exists
            print(f"\n1. Checking merchant: {test_merchant_id}")
            cursor.execute("""
                SELECT merchant_id, authorization_key, module_secret, aes_iv, aes_key
                FROM merchants WHERE merchant_id = %s
            """, (test_merchant_id,))
            merchant = cursor.fetchone()
            
            if merchant:
                print("✓ Merchant found")
                print(f"  - merchant_id: {merchant['merchant_id']}")
                print(f"  - authorization_key: {merchant['authorization_key'][:20]}...")
                print(f"  - module_secret: {merchant['module_secret'][:20]}...")
                print(f"  - aes_iv exists: {bool(merchant.get('aes_iv'))}")
                print(f"  - aes_key exists: {bool(merchant.get('aes_key'))}")
            else:
                print(f"❌ Merchant {test_merchant_id} not found!")
                return
            
            # Check IP whitelist table
            print("\n2. Checking merchant_ip_whitelist table")
            try:
                cursor.execute("""
                    SELECT ip_address as ip, created_at FROM merchant_ip_whitelist
                    WHERE merchant_id = %s ORDER BY created_at DESC
                """, (test_merchant_id,))
                ip_whitelist = cursor.fetchall()
                print(f"✓ IP whitelist query successful ({len(ip_whitelist)} IPs found)")
                for ip in ip_whitelist:
                    print(f"  - {ip['ip']} (added: {ip['created_at']})")
            except Exception as e:
                print(f"❌ IP whitelist query failed: {e}")
                print("\nChecking if merchant_ip_whitelist table exists...")
                cursor.execute("SHOW TABLES LIKE 'merchant_ip_whitelist'")
                if not cursor.fetchone():
                    print("❌ Table 'merchant_ip_whitelist' does not exist!")
                else:
                    print("✓ Table exists, checking columns...")
                    cursor.execute("DESCRIBE merchant_ip_whitelist")
                    columns = cursor.fetchall()
                    print("Columns:")
                    for col in columns:
                        print(f"  - {col}")
            
            # Check callbacks table
            print("\n3. Checking merchant_callbacks table")
            try:
                cursor.execute("""
                    SELECT payin_callback_url, payout_callback_url
                    FROM merchant_callbacks WHERE merchant_id = %s
                """, (test_merchant_id,))
                callbacks = cursor.fetchone()
                if callbacks:
                    print("✓ Callbacks found")
                    print(f"  - payin_callback_url: {callbacks.get('payin_callback_url', 'Not set')}")
                    print(f"  - payout_callback_url: {callbacks.get('payout_callback_url', 'Not set')}")
                else:
                    print("⚠ No callbacks found for this merchant")
            except Exception as e:
                print(f"❌ Callbacks query failed: {e}")
                print("\nChecking if merchant_callbacks table exists...")
                cursor.execute("SHOW TABLES LIKE 'merchant_callbacks'")
                if not cursor.fetchone():
                    print("❌ Table 'merchant_callbacks' does not exist!")
                else:
                    print("✓ Table exists, checking columns...")
                    cursor.execute("DESCRIBE merchant_callbacks")
                    columns = cursor.fetchall()
                    print("Columns:")
                    for col in columns:
                        print(f"  - {col}")
            
            print("\n" + "=" * 60)
            print("DIAGNOSTIC COMPLETE")
            print("=" * 60)
            
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        conn.close()

if __name__ == "__main__":
    check_credentials_endpoint()
