#!/usr/bin/env python3
"""
Fix IP security tables - create merchant_ip_security and ip_security_logs if missing
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database import get_db_connection

def fix_ip_security_tables():
    """Create or migrate IP security tables"""
    print("=" * 80)
    print("FIXING IP SECURITY TABLES")
    print("=" * 80)
    
    conn = get_db_connection()
    
    if not conn:
        print("❌ Database connection failed!")
        return False
    
    try:
        with conn.cursor() as cursor:
            # Check if merchant_ip_whitelist exists
            cursor.execute("""
                SELECT COUNT(*) as count
                FROM information_schema.tables 
                WHERE table_schema = DATABASE() 
                AND table_name = 'merchant_ip_whitelist'
            """)
            whitelist_exists = cursor.fetchone()['count'] > 0
            
            # Check if merchant_ip_security exists
            cursor.execute("""
                SELECT COUNT(*) as count
                FROM information_schema.tables 
                WHERE table_schema = DATABASE() 
                AND table_name = 'merchant_ip_security'
            """)
            security_exists = cursor.fetchone()['count'] > 0
            
            # Strategy: Use merchant_ip_security as the standard table
            if not security_exists:
                if whitelist_exists:
                    print("\n1. Renaming merchant_ip_whitelist to merchant_ip_security...")
                    cursor.execute("""
                        RENAME TABLE merchant_ip_whitelist TO merchant_ip_security
                    """)
                    print("   ✓ Renamed")
                else:
                    print("\n1. Creating merchant_ip_security table...")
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
                print("\n1. merchant_ip_security table already exists")
                
                # Check if it has the required columns
                cursor.execute("""
                    SELECT COLUMN_NAME 
                    FROM information_schema.COLUMNS 
                    WHERE TABLE_SCHEMA = DATABASE() 
                    AND TABLE_NAME = 'merchant_ip_security'
                """)
                columns = [row['COLUMN_NAME'] for row in cursor.fetchall()]
                
                if 'is_active' not in columns:
                    print("   Adding is_active column...")
                    cursor.execute("""
                        ALTER TABLE merchant_ip_security 
                        ADD COLUMN is_active BOOLEAN DEFAULT TRUE AFTER ip_address
                    """)
                    print("   ✓ Added")
                
                if 'description' not in columns:
                    print("   Adding description column...")
                    cursor.execute("""
                        ALTER TABLE merchant_ip_security 
                        ADD COLUMN description VARCHAR(255) AFTER ip_address
                    """)
                    print("   ✓ Added")
                
                if 'created_by' not in columns:
                    print("   Adding created_by column...")
                    cursor.execute("""
                        ALTER TABLE merchant_ip_security 
                        ADD COLUMN created_by VARCHAR(50) AFTER description
                    """)
                    print("   ✓ Added")
            
            # Check if ip_security_logs exists
            cursor.execute("""
                SELECT COUNT(*) as count
                FROM information_schema.tables 
                WHERE table_schema = DATABASE() 
                AND table_name = 'ip_security_logs'
            """)
            logs_exists = cursor.fetchone()['count'] > 0
            
            if not logs_exists:
                print("\n2. Creating ip_security_logs table...")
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
                print("\n2. ip_security_logs table already exists")
            
            conn.commit()
            
            print("\n" + "=" * 80)
            print("✓ IP SECURITY TABLES FIXED")
            print("=" * 80)
            print("\nNext steps:")
            print("1. Restart gunicorn: sudo systemctl restart gunicorn")
            print("2. Refresh the admin panel IP Security page")
            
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
    success = fix_ip_security_tables()
    sys.exit(0 if success else 1)
