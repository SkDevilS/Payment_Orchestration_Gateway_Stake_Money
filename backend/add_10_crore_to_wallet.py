#!/usr/bin/env python3
"""
Script to add 10 Crore (1,000,000,000 INR) to admin wallet
Usage: python add_10_crore_to_wallet.py
"""

import sys
from wallet_service import WalletService
from database import get_db_connection

def check_and_list_admin_users():
    """Check what admin users exist in the database"""
    try:
        conn = get_db_connection()
        if not conn:
            print("❌ Database connection failed")
            return None
        
        with conn.cursor() as cursor:
            cursor.execute("SELECT admin_id, username, email FROM admin_users")
            users = cursor.fetchall()
        
        conn.close()
        return users
    except Exception as e:
        print(f"Error checking admin users: {e}")
        return None

def add_10_crore_to_wallet():
    """Add 10 crore to admin wallet"""
    
    # Amount: 10 Crore = 1,000,000,000 INR
    amount = 1000000000.00
    description = 'Manual credit: Adding 10 Crore to admin wallet'
    reference_id = 'MANUAL_CREDIT_10CR'
    
    print("=" * 60)
    print("Adding 10 Crore to Admin Wallet")
    print("=" * 60)
    
    # First, check what admin users exist
    print("\nChecking available admin users...")
    admin_users = check_and_list_admin_users()
    
    if not admin_users:
        print("❌ No admin users found in the database!")
        print("\nPlease create an admin user first or check database connection.")
        return
    
    print(f"\nFound {len(admin_users)} admin user(s):")
    for i, user in enumerate(admin_users, 1):
        print(f"{i}. Admin ID: {user.get('admin_id')} | Username: {user.get('username', 'N/A')} | Email: {user.get('email', 'N/A')}")
    
    # Let user select which admin to credit
    if len(admin_users) == 1:
        admin_id = admin_users[0].get('admin_id')
        print(f"\nUsing admin ID: {admin_id}")
    else:
        try:
            choice = int(input(f"\nSelect admin user (1-{len(admin_users)}): "))
            if 1 <= choice <= len(admin_users):
                admin_id = admin_users[choice - 1].get('admin_id')
            else:
                print("Invalid choice!")
                return
        except ValueError:
            print("Invalid input!")
            return
    
    print("\n" + "=" * 60)
    print(f"Admin ID: {admin_id}")
    print(f"Amount: ₹{amount:,.2f} (10 Crore)")
    print(f"Description: {description}")
    print(f"Reference ID: {reference_id}")
    print("=" * 60)
    
    # Confirm before proceeding
    confirm = input("\nDo you want to proceed? (yes/no): ").strip().lower()
    if confirm != 'yes':
        print("Operation cancelled.")
        return
    
    # Initialize wallet service
    wallet_service = WalletService()
    
    # Get current balance
    print("\nFetching current wallet balance...")
    current_wallet = wallet_service.get_admin_wallet(admin_id)
    
    if current_wallet and current_wallet.get('success'):
        current_balance = current_wallet.get('main_balance', 0)
        print(f"Current Balance: ₹{current_balance:,.2f}")
    else:
        print("Warning: Could not fetch current balance (wallet may not exist yet)")
        current_balance = 0
    
    # Credit the wallet
    print("\nCrediting wallet...")
    result = wallet_service.credit_admin_wallet(
        admin_id=admin_id,
        amount=amount,
        description=description,
        reference_id=reference_id
    )
    
    if result.get('success'):
        print("\n✓ SUCCESS!")
        print("=" * 60)
        print(f"Transaction ID: {result.get('txn_id')}")
        print(f"Balance Before: ₹{result.get('balance_before', 0):,.2f}")
        print(f"Amount Credited: ₹{amount:,.2f}")
        print(f"Balance After: ₹{result.get('balance_after', 0):,.2f}")
        print("=" * 60)
        
        # Verify the new balance
        print("\nVerifying new balance...")
        verify_wallet = wallet_service.get_admin_wallet(admin_id)
        if verify_wallet.get('success'):
            verified_balance = verify_wallet.get('main_balance', 0)
            print(f"Verified Balance: ₹{verified_balance:,.2f}")
            
            if abs(verified_balance - result.get('balance_after', 0)) < 0.01:
                print("✓ Balance verification successful!")
            else:
                print("⚠ Warning: Balance mismatch detected!")
        
    else:
        print("\n✗ FAILED!")
        print(f"Error: {result.get('message', 'Unknown error')}")
        sys.exit(1)

if __name__ == '__main__':
    try:
        add_10_crore_to_wallet()
    except KeyboardInterrupt:
        print("\n\nOperation cancelled by user.")
        sys.exit(0)
    except Exception as e:
        print(f"\n✗ Error: {e}")
        sys.exit(1)
