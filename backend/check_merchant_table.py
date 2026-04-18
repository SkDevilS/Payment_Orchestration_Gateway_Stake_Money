"""
Quick script to verify the merchants table exists and has data
"""

from database import get_db_connection

def check_merchant_table():
    """Check if merchants table exists and has data"""
    
    print("=" * 60)
    print("Checking Merchants Table")
    print("=" * 60)
    
    try:
        conn = get_db_connection()
        if not conn:
            print("❌ Database connection failed")
            return
        
        with conn.cursor() as cursor:
            # Check if table exists
            cursor.execute("""
                SELECT COUNT(*) as count 
                FROM information_schema.tables 
                WHERE table_schema = DATABASE() 
                AND table_name = 'merchants'
            """)
            result = cursor.fetchone()
            
            if result['count'] == 0:
                print("❌ Table 'merchants' does not exist")
                return
            
            print("✅ Table 'merchants' exists")
            
            # Get table structure
            cursor.execute("DESCRIBE merchants")
            columns = cursor.fetchall()
            
            print("\n📋 Table Structure:")
            for col in columns:
                print(f"   - {col['Field']}: {col['Type']}")
            
            # Get sample data
            cursor.execute("""
                SELECT merchant_id, full_name, email, mobile 
                FROM merchants 
                LIMIT 5
            """)
            merchants = cursor.fetchall()
            
            print(f"\n👥 Sample Merchants (showing {len(merchants)}):")
            for merchant in merchants:
                print(f"   - {merchant['merchant_id']}: {merchant['full_name']} ({merchant['email']})")
            
            # Get total count
            cursor.execute("SELECT COUNT(*) as total FROM merchants")
            total = cursor.fetchone()
            print(f"\n📊 Total Merchants: {total['total']}")
        
        conn.close()
        print("\n" + "=" * 60)
        print("✅ Check completed successfully!")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        print("=" * 60)

if __name__ == "__main__":
    check_merchant_table()
