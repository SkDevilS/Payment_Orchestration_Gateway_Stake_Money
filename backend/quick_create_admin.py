#!/usr/bin/env python3
"""
Quick script to create admin user without prompts
"""

import bcrypt
import pymysql
from datetime import datetime
import sys
import os

# Add the backend directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    from config import Config
except ImportError:
    print("Error: Cannot import config. Make sure you're in the backend directory.")
    sys.exit(1)

def create_admin_directly():
    """Create admin user directly using pymysql"""
    try:
        # Connect to database
        connection = pymysql.connect(
            host=Config.DB_HOST,
            user=Config.DB_USER,
            password=Config.DB_PASSWORD,
            database=Config.DB_NAME,
            cursorclass=pymysql.cursors.DictCursor,
            charset='utf8mb4'
        )
        
        print("✅ Connected to database")
        
        with connection.cursor() as cursor:
            # Hash the password
            password_hash = bcrypt.hashpw("Admin@123".encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
            
            # Check if admin already exists
            cursor.execute("SELECT admin_id FROM admin_users WHERE admin_id = %s", ("admin@moneystake.in",))
            existing = cursor.fetchone()
            
            if existing:
                print("⚠️  Admin user already exists. Updating password...")
                cursor.execute("""
                    UPDATE admin_users 
                    SET password_hash = %s, password_changed_at = %s, is_active = TRUE
                    WHERE admin_id = %s
                """, (password_hash, datetime.now(), "admin@moneystake.in"))
            else:
                print("Creating new admin user...")
                cursor.execute("""
                    INSERT INTO admin_users (
                        admin_id, password_hash, is_active, created_at, password_changed_at
                    ) VALUES (%s, %s, %s, %s, %s)
                """, ("admin@moneystake.in", password_hash, True, datetime.now(), datetime.now()))
            
            # Create admin wallet if not exists
            cursor.execute("""
                INSERT IGNORE INTO admin_wallet (admin_id, main_balance, unsettled_balance)
                VALUES (%s, 0.00, 0.00)
            """, ("admin@moneystake.in",))
            
            connection.commit()
            print("✅ Admin user created/updated successfully!")
            print("")
            print("Login Credentials:")
            print("Email: admin@moneystake.in")
            print("Password: Admin@123")
            print("")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False
    finally:
        if 'connection' in locals():
            connection.close()
    
    return True

if __name__ == "__main__":
    print("=== Quick Admin User Creator ===")
    create_admin_directly()