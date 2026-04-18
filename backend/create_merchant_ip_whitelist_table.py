#!/usr/bin/env python3
"""
Create merchant_ip_whitelist table
"""
import pymysql
from database import get_db_connection

def create_ip_whitelist_table():
    """Create the merchant_ip_whitelist table"""
    
    print("=" * 60)
    print("CREATING MERCHANT_IP_WHITELIST TABLE")
    print("=" * 60)
    
    conn = get_db_connection()
    if not conn:
        print("❌ Database connection failed!")
        return False
    
    try:
        with conn.cursor() as cursor:
            # Check if table already exists
            cursor.execute("SHOW TABLES LIKE 'merchant_ip_whitelist'")
            if cursor.fetchone():
                print("⚠ Table 'merchant_ip_whitelist' already exists")
                return True
            
            # Create the table
            print("\nCreating merchant_ip_whitelist table...")
            create_table_sql = """
            CREATE TABLE merchant_ip_whitelist (
                id INT AUTO_INCREMENT PRIMARY KEY,
                merchant_id VARCHAR(50) NOT NULL,
                ip_address VARCHAR(45) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                FOREIGN KEY (merchant_id) REFERENCES merchants(merchant_id) ON DELETE CASCADE,
                UNIQUE KEY unique_merchant_ip (merchant_id, ip_address),
                INDEX idx_merchant_id (merchant_id)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
            """
            
            cursor.execute(create_table_sql)
            conn.commit()
            print("✓ Table created successfully!")
            
            # Verify table structure
            print("\nVerifying table structure...")
            cursor.execute("DESCRIBE merchant_ip_whitelist")
            columns = cursor.fetchall()
            print("\nTable columns:")
            for col in columns:
                print(f"  - {col['Field']}: {col['Type']} {col['Null']} {col['Key']}")
            
            print("\n" + "=" * 60)
            print("TABLE CREATION COMPLETE")
            print("=" * 60)
            return True
            
    except Exception as e:
        print(f"\n❌ Error creating table: {e}")
        import traceback
        traceback.print_exc()
        conn.rollback()
        return False
    finally:
        conn.close()

if __name__ == "__main__":
    success = create_ip_whitelist_table()
    exit(0 if success else 1)
