#!/usr/bin/env python3
"""Check actual pg_partner names in service_routing table"""

from database import get_db_connection

def check_service_routing():
    conn = get_db_connection()
    if not conn:
        print("❌ Database connection failed")
        return
    
    cursor = conn.cursor()
    
    print("\n" + "="*60)
    print("SERVICE ROUTING - PG PARTNER NAMES")
    print("="*60)
    
    # Get all unique pg_partner names for PAYIN
    print("\n📥 PAYIN APIs:")
    print("-" * 60)
    cursor.execute("""
        SELECT DISTINCT pg_partner, COUNT(*) as count
        FROM service_routing
        WHERE service_type = 'PAYIN'
        GROUP BY pg_partner
        ORDER BY pg_partner
    """)
    
    payin_apis = cursor.fetchall()
    for api in payin_apis:
        print(f"  • {api['pg_partner']:<30} (Routes: {api['count']})")
    
    # Get all unique pg_partner names for PAYOUT
    print("\n📤 PAYOUT APIs:")
    print("-" * 60)
    cursor.execute("""
        SELECT DISTINCT pg_partner, COUNT(*) as count
        FROM service_routing
        WHERE service_type = 'PAYOUT'
        GROUP BY pg_partner
        ORDER BY pg_partner
    """)
    
    payout_apis = cursor.fetchall()
    for api in payout_apis:
        print(f"  • {api['pg_partner']:<30} (Routes: {api['count']})")
    
    # Check actual transaction data
    print("\n" + "="*60)
    print("ACTUAL TRANSACTION DATA")
    print("="*60)
    
    # Check PAYIN transactions
    print("\n📥 PAYIN Transactions (pg_partner names):")
    print("-" * 60)
    cursor.execute("""
        SELECT DISTINCT pg_partner, COUNT(*) as count
        FROM payin_transactions
        GROUP BY pg_partner
        ORDER BY pg_partner
    """)
    
    payin_txns = cursor.fetchall()
    for txn in payin_txns:
        print(f"  • {txn['pg_partner']:<30} (Transactions: {txn['count']})")
    
    # Check PAYOUT transactions
    print("\n📤 PAYOUT Transactions (pg_partner names):")
    print("-" * 60)
    cursor.execute("""
        SELECT DISTINCT pg_partner, COUNT(*) as count
        FROM payout_transactions
        GROUP BY pg_partner
        ORDER BY pg_partner
    """)
    
    payout_txns = cursor.fetchall()
    for txn in payout_txns:
        print(f"  • {txn['pg_partner']:<30} (Transactions: {txn['count']})")
    
    # Check Viyonapay txn_id prefixes
    print("\n" + "="*60)
    print("VIYONAPAY TXN_ID PREFIXES")
    print("="*60)
    cursor.execute("""
        SELECT 
            SUBSTRING(txn_id, 1, 10) as prefix,
            COUNT(*) as count
        FROM payin_transactions
        WHERE pg_partner = 'Viyonapay' OR pg_partner LIKE 'VIYONAPAY%'
        GROUP BY SUBSTRING(txn_id, 1, 10)
        ORDER BY count DESC
        LIMIT 20
    """)
    
    viyona_prefixes = cursor.fetchall()
    if viyona_prefixes:
        print("\nTop 20 Viyonapay txn_id prefixes:")
        for prefix in viyona_prefixes:
            print(f"  • {prefix['prefix']:<30} (Count: {prefix['count']})")
    else:
        print("\n  No Viyonapay transactions found")
    
    cursor.close()
    conn.close()
    
    print("\n" + "="*60)
    print("✅ Check complete!")
    print("="*60 + "\n")

if __name__ == '__main__':
    check_service_routing()
