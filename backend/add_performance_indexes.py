#!/usr/bin/env python3
"""
Add Performance Indexes to Database
Run this to optimize query performance and reduce database load
"""

from database_pooled import get_db_connection
import sys

def add_indexes():
    """Add missing indexes for better query performance"""
    
    conn = get_db_connection()
    if not conn:
        print("❌ Database connection failed")
        return False
    
    try:
        with conn.cursor() as cursor:
            print("=" * 80)
            print("Adding Performance Indexes")
            print("=" * 80)
            
            indexes = [
                # Payin transaction indexes
                ("idx_payin_merchant_status", 
                 "CREATE INDEX idx_payin_merchant_status ON payin_transactions(merchant_id, status, created_at)",
                 "Payin: merchant + status + date lookup"),
                
                ("idx_payin_order_id", 
                 "CREATE INDEX idx_payin_order_id ON payin_transactions(order_id)",
                 "Payin: order_id lookup"),
                
                ("idx_payin_pg_txn_id", 
                 "CREATE INDEX idx_payin_pg_txn_id ON payin_transactions(pg_txn_id)",
                 "Payin: payment gateway transaction ID lookup"),
                
                ("idx_payin_status_created", 
                 "CREATE INDEX idx_payin_status_created ON payin_transactions(status, created_at)",
                 "Payin: status-based queries with date"),
                
                # Payout transaction indexes
                ("idx_payout_merchant_status", 
                 "CREATE INDEX idx_payout_merchant_status ON payout_transactions(merchant_id, status, created_at)",
                 "Payout: merchant + status + date lookup"),
                
                ("idx_payout_order_id", 
                 "CREATE INDEX idx_payout_order_id ON payout_transactions(order_id)",
                 "Payout: order_id lookup"),
                
                ("idx_payout_reference_id", 
                 "CREATE INDEX idx_payout_reference_id ON payout_transactions(reference_id)",
                 "Payout: reference_id lookup"),
                
                ("idx_payout_pg_txn_id", 
                 "CREATE INDEX idx_payout_pg_txn_id ON payout_transactions(pg_txn_id)",
                 "Payout: payment gateway transaction ID lookup"),
                
                ("idx_payout_status_created", 
                 "CREATE INDEX idx_payout_status_created ON payout_transactions(status, created_at)",
                 "Payout: status-based queries with date"),
                
                # Wallet transaction indexes
                ("idx_wallet_txn_merchant_date", 
                 "CREATE INDEX idx_wallet_txn_merchant_date ON merchant_wallet_transactions(merchant_id, created_at)",
                 "Wallet: merchant transaction history"),
                
                ("idx_wallet_txn_reference", 
                 "CREATE INDEX idx_wallet_txn_reference ON merchant_wallet_transactions(reference_id)",
                 "Wallet: reference_id lookup"),
                
                ("idx_wallet_txn_type_date", 
                 "CREATE INDEX idx_wallet_txn_type_date ON merchant_wallet_transactions(txn_type, created_at)",
                 "Wallet: transaction type queries"),
                
                # Admin wallet transaction indexes
                ("idx_admin_wallet_txn_date", 
                 "CREATE INDEX idx_admin_wallet_txn_date ON admin_wallet_transactions(admin_id, created_at)",
                 "Admin wallet: transaction history"),
                
                ("idx_admin_wallet_txn_type", 
                 "CREATE INDEX idx_admin_wallet_txn_type ON admin_wallet_transactions(wallet_type, txn_type, created_at)",
                 "Admin wallet: type-based queries"),
                
                # Callback logs indexes
                ("idx_callback_logs_txn", 
                 "CREATE INDEX idx_callback_logs_txn ON callback_logs(txn_id, created_at)",
                 "Callback logs: transaction lookup"),
                
                ("idx_callback_logs_merchant", 
                 "CREATE INDEX idx_callback_logs_merchant ON callback_logs(merchant_id, created_at)",
                 "Callback logs: merchant lookup"),
                
                # Service routing indexes
                ("idx_service_routing_lookup", 
                 "CREATE INDEX idx_service_routing_lookup ON service_routing(merchant_id, service_type, is_active)",
                 "Service routing: fast gateway lookup"),
                
                # Activity logs indexes
                ("idx_activity_logs_admin", 
                 "CREATE INDEX idx_activity_logs_admin ON admin_activity_logs(admin_id, created_at)",
                 "Activity logs: admin history"),
                
                ("idx_activity_logs_action", 
                 "CREATE INDEX idx_activity_logs_action ON admin_activity_logs(action, status, created_at)",
                 "Activity logs: action-based queries"),
            ]
            
            added_count = 0
            skipped_count = 0
            
            for index_name, create_sql, description in indexes:
                try:
                    # Check if index already exists
                    cursor.execute(f"""
                        SELECT COUNT(*) as count 
                        FROM information_schema.statistics 
                        WHERE table_schema = DATABASE() 
                        AND index_name = '{index_name}'
                    """)
                    
                    result = cursor.fetchone()
                    if result['count'] > 0:
                        print(f"⏭️  {description}: Already exists")
                        skipped_count += 1
                        continue
                    
                    # Create index
                    print(f"🔨 Creating: {description}...")
                    cursor.execute(create_sql)
                    conn.commit()
                    print(f"✅ {description}: Created successfully")
                    added_count += 1
                    
                except Exception as e:
                    print(f"⚠️  {description}: {str(e)}")
                    conn.rollback()
            
            print("=" * 80)
            print(f"✅ Added {added_count} new indexes")
            print(f"⏭️  Skipped {skipped_count} existing indexes")
            print("=" * 80)
            
            # Analyze tables for query optimization
            print("\n🔍 Analyzing tables for query optimization...")
            tables = [
                'payin_transactions',
                'payout_transactions',
                'merchant_wallet_transactions',
                'admin_wallet_transactions',
                'callback_logs',
                'service_routing',
                'admin_activity_logs'
            ]
            
            for table in tables:
                try:
                    cursor.execute(f"ANALYZE TABLE {table}")
                    print(f"✅ Analyzed: {table}")
                except Exception as e:
                    print(f"⚠️  Failed to analyze {table}: {e}")
            
            print("=" * 80)
            print("✅ Performance optimization complete!")
            print("\nNext steps:")
            print("1. Restart gunicorn: sudo systemctl restart gunicorn")
            print("2. Monitor performance: watch -n 1 'netstat -an | grep :5000 | wc -l'")
            print("3. Check logs: sudo journalctl -u gunicorn -f")
            print("=" * 80)
            
            return True
            
    except Exception as e:
        print(f"❌ Error adding indexes: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        conn.close()

if __name__ == '__main__':
    success = add_indexes()
    sys.exit(0 if success else 1)
