#!/usr/bin/env python3
"""
Create complete IP security schema based on backend code analysis
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database import get_db_connection

def create_complete_schema():
    """Create complete IP security schema with all required columns"""
    print("=" * 80)
    print("CREATING COMPLETE IP SECURITY SCHEMA")
    print("=" * 80)
    
    conn = get_db_connection()
    
    if not conn:
        print("❌ Database connection failed!")
        return False
    
    try:
        with conn.cursor() as cursor:
            # ===== STEP 1: Handle merchant_ip_security table =====
            print("\n1. Setting up merchant_ip_security table...")
            
            # Check if old table exists
            cursor.execute("""
                SELECT COUNT(*) as count
                FROM information_schema.tables 
                WHERE table_schema = DATABASE() 
                AND table_name = 'merchant_ip_whitelist'
            """)
            whitelist_exists = cursor.fetchone()['count'] > 0
            
            # Check if new table exists
            cursor.execute("""
                SELECT COUNT(*) as count
                FROM information_schema.tables 
                WHERE table_schema = DATABASE() 
                AND table_name = 'merchant_ip_security'
            """)
            security_exists = cursor.fetchone()['count'] > 0
            
            if not security_exists:
                if whitelist_exists:
                    print("   Renaming merchant_ip_whitelist to merchant_ip_security...")
                    cursor.execute("RENAME TABLE merchant_ip_whitelist TO merchant_ip_security")
                    print("   ✓ Renamed")
                else:
                    print("   Creating merchant_ip_security table...")
                    cursor.execute("""
                        CREATE TABLE merchant_ip_security (
                            id INT AUTO_INCREMENT PRIMARY KEY,
                            merchant_id VARCHAR(50) NOT NULL,
                            ip_address VARCHAR(45) NOT NULL,
                            description VARCHAR(255),
                            is_active BOOLEAN DEFAULT TRUE,
                            created_by VARCHAR(50),
                            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                            FOREIGN KEY (merchant_id) REFERENCES merchants(merchant_id) ON DELETE CASCADE,
                            UNIQUE KEY unique_merchant_ip (merchant_id, ip_address),
                            INDEX idx_merchant_id (merchant_id),
                            INDEX idx_is_active (is_active)
                        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
                    """)
                    print("   ✓ Created")
            else:
                print("   ✓ Table exists")
            
            # Check and add missing columns
            cursor.execute("""
                SELECT COLUMN_NAME 
                FROM information_schema.COLUMNS 
                WHERE TABLE_SCHEMA = DATABASE() 
                AND TABLE_NAME = 'merchant_ip_security'
            """)
            columns = [row['COLUMN_NAME'] for row in cursor.fetchall()]
            
            columns_to_add = {
                'description': "VARCHAR(255) AFTER ip_address",
                'is_active': "BOOLEAN DEFAULT TRUE AFTER description",
                'created_by': "VARCHAR(50) AFTER is_active"
            }
            
            for col_name, col_def in columns_to_add.items():
                if col_name not in columns:
                    print(f"   Adding {col_name} column...")
                    cursor.execute(f"ALTER TABLE merchant_ip_security ADD COLUMN {col_name} {col_def}")
                    print(f"   ✓ Added {col_name}")
            
            # ===== STEP 2: Handle ip_security_logs table =====
            print("\n2. Setting up ip_security_logs table...")
            
            cursor.execute("""
                SELECT COUNT(*) as count
                FROM information_schema.tables 
                WHERE table_schema = DATABASE() 
                AND table_name = 'ip_security_logs'
            """)
            logs_exists = cursor.fetchone()['count'] > 0
            
            if not logs_exists:
                print("   Creating ip_security_logs table...")
                cursor.execute("""
                    CREATE TABLE ip_security_logs (
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        merchant_id VARCHAR(50) NOT NULL,
                        ip_address VARCHAR(45) NOT NULL,
                        endpoint VARCHAR(255),
                        action VARCHAR(50),
                        status ENUM('ALLOWED', 'BLOCKED') NOT NULL,
                        user_agent TEXT,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (merchant_id) REFERENCES merchants(merchant_id) ON DELETE CASCADE,
                        INDEX idx_merchant_id (merchant_id),
                        INDEX idx_created_at (created_at),
                        INDEX idx_status (status)
                    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
                """)
                print("   ✓ Created")
            else:
                print("   ✓ Table exists")
                
                # Check and add user_agent column if missing
                cursor.execute("""
                    SELECT COLUMN_NAME 
                    FROM information_schema.COLUMNS 
                    WHERE TABLE_SCHEMA = DATABASE() 
                    AND TABLE_NAME = 'ip_security_logs'
                """)
                log_columns = [row['COLUMN_NAME'] for row in cursor.fetchall()]
                
                if 'user_agent' not in log_columns:
                    print("   Adding user_agent column...")
                    cursor.execute("ALTER TABLE ip_security_logs ADD COLUMN user_agent TEXT AFTER status")
                    print("   ✓ Added user_agent")
            
            conn.commit()
            
            # ===== STEP 3: Verify schema =====
            print("\n3. Verifying schema...")
            
            cursor.execute("DESCRIBE merchant_ip_security")
            print("\n   merchant_ip_security columns:")
            for col in cursor.fetchall():
                print(f"     - {col['Field']}: {col['Type']}")
            
            cursor.execute("DESCRIBE ip_security_logs")
            print("\n   ip_security_logs columns:")
            for col in cursor.fetchall():
                print(f"     - {col['Field']}: {col['Type']}")
            
            print("\n" + "=" * 80)
            print("✓ IP SECURITY SCHEMA COMPLETE")
            print("=" * 80)
            print("\nNext steps:")
            print("1. Restart gunicorn: sudo systemctl restart gunicorn")
            print("2. Refresh the admin panel")
            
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
    success = create_complete_schema()
    sys.exit(0 if success else 1)
