#!/usr/bin/env python3
"""
Script to add 10 Crore (1,000,000,000 INR) to admin wallet via manual adjustment
This adds a transaction that will be included in the admin balance calculation
"""

from database import get_db_connection
import uuid
from datetime import datetime

def generate_txn_id(prefix='AWT'):
    """Generate unique transaction ID"""
    return f"{prefix}{uuid.uuid4().hex[:12].upper()}"

def add_manual_adjustment():
    """Add 10 crore as manual adjustment to admin wallet"""
    
    # Amount: 10 Crore = 1,000,000,000 INR
    amount = 1000000000.00
    admin_id = 'admin@moneystake.in'  # Using the admin ID from your database
    description = 'Manual balance adjustment: Adding 10 Crore initial capital'
    reference_id = 'MANUAL_ADJ_10CR_' + datetime.now().strftime('%Y%m%d%H%M%S')
    
    print("=" * 70)
    print("Adding 10 Crore to Admin Wallet via Manual Adjustment")
    print("=" * 70)
    print(f"Admin ID: {admin_id}")
    print(f"Amount: ₹{amount:,.2f} (10 Crore)")
    print(f"Description: {description}")
    print(f"Reference ID: {reference_id}")
    print("=" * 70)
    
    # Confirm before proceeding
    confirm = input("\nDo you want to proceed? (yes/no): ").strip().lower()
    if confirm != 'yes':
        print("Operation cancelled.")
        return
    
    try:
        conn = get_db_connection()
        if not conn:
            print("❌ Database connection failed")
            return
        
        with conn.cursor() as cursor:
            # Check if admin_wallet entry exists
            cursor.execute("""
                SELECT main_balance, unsettled_balance 
                FROM admin_wallet 
                WHERE admin_id = %s
            """, (admin_id,))
            wallet = cursor.fetchone()
            
            if not wallet:
                print(f"\n⚠ Admin wallet entry not found for {admin_id}")
                print("Creating admin wallet entry...")
                cursor.execute("""
                    INSERT INTO admin_wallet (admin_id, main_balance, unsettled_balance)
                    VALUES (%s, 0.00, 0.00)
                """, (admin_id,))
                balance_before = 0.00
            else:
                balance_before = float(wallet['main_balance'])
            
            # Calculate new balance
            balance_after = balance_before + amount
            
            # Update admin_wallet main_balance
            cursor.execute("""
                UPDATE admin_wallet 
                SET main_balance = main_balance + %s
                WHERE admin_id = %s
            """, (amount, admin_id))
            
            # Insert transaction record with manual adjustment description
            txn_id = generate_txn_id('AWT')
            cursor.execute("""
                INSERT INTO admin_wallet_transactions 
                (admin_id, txn_id, txn_type, amount, balance_before, balance_after, 
                 description, reference_id, created_at)
                VALUES (%s, %s, 'CREDIT', %s, %s, %s, %s, %s, NOW())
            """, (admin_id, txn_id, amount, balance_before, balance_after, 
                  description, reference_id))
            
            conn.commit()
            
            print("\n✓ SUCCESS!")
            print("=" * 70)
            print(f"Transaction ID: {txn_id}")
            print(f"Balance Before: ₹{balance_before:,.2f}")
            print(f"Amount Credited: ₹{amount:,.2f}")
            print(f"Balance After: ₹{balance_after:,.2f}")
            print("=" * 70)
            
            # Verify the transaction was recorded
            print("\nVerifying transaction record...")
            cursor.execute("""
                SELECT txn_id, txn_type, amount, description, created_at
                FROM admin_wallet_transactions
                WHERE txn_id = %s
            """, (txn_id,))
            txn = cursor.fetchone()
            
            if txn:
                print("✓ Transaction recorded successfully!")
                print(f"  TXN ID: {txn['txn_id']}")
                print(f"  Type: {txn['txn_type']}")
                print(f"  Amount: ₹{float(txn['amount']):,.2f}")
                print(f"  Description: {txn['description']}")
                print(f"  Created: {txn['created_at']}")
            
            # Show updated admin_wallet balance
            print("\nVerifying admin_wallet table...")
            cursor.execute("""
                SELECT main_balance, unsettled_balance
                FROM admin_wallet
                WHERE admin_id = %s
            """, (admin_id,))
            wallet = cursor.fetchone()
            
            if wallet:
                print("✓ Admin wallet updated successfully!")
                print(f"  Main Balance: ₹{float(wallet['main_balance']):,.2f}")
                print(f"  Unsettled Balance: ₹{float(wallet['unsettled_balance']):,.2f}")
            
            print("\n" + "=" * 70)
            print("✓ 10 Crore has been successfully added to admin wallet!")
            print("  You can verify this in the Admin Panel → Fund Manager → TopUp Fund")
            print("=" * 70)
        
        conn.close()
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return

if __name__ == '__main__':
    try:
        add_manual_adjustment()
    except KeyboardInterrupt:
        print("\n\nOperation cancelled by user.")
    except Exception as e:
        print(f"\n✗ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
