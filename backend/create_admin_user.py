#!/usr/bin/env python3
"""
Script to create the initial admin user for MoneyStake application
Usage: python3 create_admin_user.py
"""

import bcrypt
import sys
import os
from datetime import datetime

# Add the backend directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    from database_pooled import get_db_connection, init_database
    from config import Config
except ImportError as e:
    print(f"Import error: {e}")
    print("Make sure you're in the backend directory and have installed all dependencies")
    sys.exit(1)

def hash_password(password):
    """Hash password using bcrypt"""
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def create_admin_user(admin_id, password, pin=None):
    """Create admin user in the database"""
    try:
        # First, initialize database if not already done
        print("Initializing database...")
        init_database()
        
        # Get database connection
        connection = get_db_connection()
        if not connection:
            print("❌ Failed to connect to database")
            return False
        
        with connection.cursor() as cursor:
            # Check if admin user already exists
            cursor.execute("SELECT admin_id FROM admin_users WHERE admin_id = %s", (admin_id,))
            existing_user = cursor.fetchone()
            
            if existing_user:
                print(f"⚠️  Admin user '{admin_id}' already exists!")
                
                # Ask if user wants to update password
                response = input("Do you want to update the password? (y/n): ").lower().strip()
                if response == 'y':
                    password_hash = hash_password(password)
                    pin_hash = hash_password(pin) if pin else None
                    
                    cursor.execute("""
                        UPDATE admin_users 
                        SET password_hash = %s, pin_hash = %s, password_changed_at = %s, must_change_password = FALSE
                        WHERE admin_id = %s
                    """, (password_hash, pin_hash, datetime.now(), admin_id))
                    
                    connection.commit()
                    print(f"✅ Password updated for admin user '{admin_id}'")
                    return True
                else:
                    print("❌ Operation cancelled")
                    return False
            
            # Create new admin user
            password_hash = hash_password(password)
            pin_hash = hash_password(pin) if pin else None
            
            cursor.execute("""
                INSERT INTO admin_users (
                    admin_id, password_hash, pin_hash, is_active, 
                    created_at, password_changed_at, must_change_password
                ) VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, (
                admin_id, password_hash, pin_hash, True, 
                datetime.now(), datetime.now(), False
            ))
            
            # Create admin wallet
            cursor.execute("""
                INSERT INTO admin_wallet (admin_id, main_balance, unsettled_balance)
                VALUES (%s, 0.00, 0.00)
                ON DUPLICATE KEY UPDATE admin_id = admin_id
            """, (admin_id,))
            
            connection.commit()
            print(f"✅ Admin user '{admin_id}' created successfully!")
            
            # Log the creation activity
            cursor.execute("""
                INSERT INTO admin_activity_logs (
                    admin_id, action, ip_address, status, created_at
                ) VALUES (%s, %s, %s, %s, %s)
            """, (admin_id, 'ACCOUNT_CREATED', '127.0.0.1', 'SUCCESS', datetime.now()))
            
            connection.commit()
            return True
            
    except Exception as e:
        print(f"❌ Error creating admin user: {e}")
        return False
    finally:
        if connection:
            connection.close()

def main():
    """Main function"""
    print("=== MoneyStake Admin User Creator ===")
    print("")
    
    # Default admin credentials
    default_admin_id = "admin@moneystake.in"
    default_password = "Admin@123"
    
    print(f"Creating admin user with:")
    print(f"Admin ID: {default_admin_id}")
    print(f"Password: {default_password}")
    print("")
    
    # Ask for confirmation
    response = input("Do you want to proceed with these credentials? (y/n): ").lower().strip()
    if response != 'y':
        print("❌ Operation cancelled")
        return
    
    # Optional PIN
    pin_response = input("Do you want to set a PIN for this admin? (y/n): ").lower().strip()
    pin = None
    if pin_response == 'y':
        pin = input("Enter PIN (4-6 digits): ").strip()
        if not pin.isdigit() or len(pin) < 4 or len(pin) > 6:
            print("❌ Invalid PIN. PIN should be 4-6 digits.")
            return
    
    # Create admin user
    success = create_admin_user(default_admin_id, default_password, pin)
    
    if success:
        print("")
        print("🎉 Admin user created successfully!")
        print("")
        print("Login credentials:")
        print(f"  Email: {default_admin_id}")
        print(f"  Password: {default_password}")
        if pin:
            print(f"  PIN: {pin}")
        print("")
        print("You can now login to the admin panel at: https://admin.moneystake.in")
        print("")
        print("⚠️  IMPORTANT: Change the default password after first login!")
    else:
        print("❌ Failed to create admin user")

if __name__ == "__main__":
    main()