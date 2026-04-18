#!/usr/bin/env python3
"""
Check existing admin users in the database
"""

from database import get_db_connection

def check_admin_users():
    """Check what admin users exist"""
    try:
        conn = get_db_connection()
        if not conn:
            print("❌ Database connection failed")
            return
        
        with conn.cursor() as cursor:
            # Check admin_users table
            print("=" * 60)
            print("Admin Users in Database")
            print("=" * 60)
            
            cursor.execute("SELECT * FROM admin_users")
            users = cursor.fetchall()
            
            if users:
                for user in users:
                    print(f"\nAdmin ID: {user.get('admin_id')}")
                    print(f"Username: {user.get('username', 'N/A')}")
                    print(f"Email: {user.get('email', 'N/A')}")
                    print("-" * 60)
            else:
                print("No admin users found!")
            
            # Check admin_wallet table
            print("\n" + "=" * 60)
            print("Admin Wallets in Database")
            print("=" * 60)
            
            cursor.execute("SELECT * FROM admin_wallet")
            wallets = cursor.fetchall()
            
            if wallets:
                for wallet in wallets:
                    print(f"\nAdmin ID: {wallet.get('admin_id')}")
                    print(f"Main Balance: ₹{wallet.get('main_balance', 0):,.2f}")
                    print(f"Unsettled Balance: ₹{wallet.get('unsettled_balance', 0):,.2f}")
                    print("-" * 60)
            else:
                print("No admin wallets found!")
        
        conn.close()
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == '__main__':
    check_admin_users()
