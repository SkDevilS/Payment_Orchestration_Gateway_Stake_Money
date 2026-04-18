#!/usr/bin/env python3
"""
Test script for PayTouch2 Status Checker

This script tests the status checker with a dry run to verify functionality
"""

import sys
from datetime import datetime
from check_paytouch2_payout_status import PayTouch2StatusChecker

def test_dry_run():
    """Test with dry run mode"""
    print("="*80)
    print("🧪 Testing PayTouch2 Status Checker (DRY RUN)")
    print("="*80)
    print()
    
    # Create checker in dry run mode
    checker = PayTouch2StatusChecker(dry_run=True)
    
    # Run for today
    checker.run()
    
    print()
    print("✅ Dry run test completed")
    print()
    print("If you see transactions above, the script is working correctly.")
    print("To run for real, execute without --dry-run flag:")
    print("  python3 check_paytouch2_payout_status.py")
    print()

def test_specific_date():
    """Test with specific date"""
    date_str = input("Enter date to check (YYYY-MM-DD) or press Enter for today: ").strip()
    
    if not date_str:
        date_str = None
    else:
        try:
            datetime.strptime(date_str, '%Y-%m-%d')
        except ValueError:
            print("❌ Invalid date format. Use YYYY-MM-DD")
            return
    
    print()
    print("="*80)
    print(f"🧪 Testing PayTouch2 Status Checker for {date_str or 'today'} (DRY RUN)")
    print("="*80)
    print()
    
    checker = PayTouch2StatusChecker(dry_run=True)
    checker.run(date_str=date_str)
    
    print()
    print("✅ Test completed")

def test_specific_merchant():
    """Test with specific merchant"""
    merchant_id = input("Enter merchant ID to check: ").strip()
    
    if not merchant_id:
        print("❌ Merchant ID is required")
        return
    
    print()
    print("="*80)
    print(f"🧪 Testing PayTouch2 Status Checker for merchant {merchant_id} (DRY RUN)")
    print("="*80)
    print()
    
    checker = PayTouch2StatusChecker(dry_run=True)
    checker.run(merchant_id=merchant_id)
    
    print()
    print("✅ Test completed")

def main():
    print()
    print("PayTouch2 Status Checker - Test Menu")
    print("="*80)
    print("1. Test with today's transactions (dry run)")
    print("2. Test with specific date (dry run)")
    print("3. Test with specific merchant (dry run)")
    print("4. Exit")
    print()
    
    choice = input("Select option (1-4): ").strip()
    
    if choice == '1':
        test_dry_run()
    elif choice == '2':
        test_specific_date()
    elif choice == '3':
        test_specific_merchant()
    elif choice == '4':
        print("Goodbye!")
        sys.exit(0)
    else:
        print("❌ Invalid option")
        sys.exit(1)

if __name__ == '__main__':
    main()
