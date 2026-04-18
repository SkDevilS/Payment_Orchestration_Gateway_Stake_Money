#!/usr/bin/env python3
"""
Test Paytouchpayin full flow - mimics merchant API call
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from paytouchpayin_service import PaytouchpayinService
import json

def test_create_order():
    """Test creating a payin order"""
    
    print("=" * 80)
    print("TESTING PAYTOUCHPAYIN ORDER CREATION")
    print("=" * 80)
    
    # Initialize service
    service = PaytouchpayinService()
    
    # Test merchant ID (use a real one from your database)
    merchant_id = "7679022140"
    
    # Order data (same format as merchant API sends)
    order_data = {
        'amount': 100,
        'orderid': 'TEST123456789',
        'payee_fname': 'Test Customer',
        'payee_mobile': '9876543210',
        'payee_email': 'test@example.com'
    }
    
    print(f"\n📦 Order Data:")
    print(json.dumps(order_data, indent=2))
    print()
    
    # Create order
    result = service.create_payin_order(merchant_id, order_data)
    
    print("\n" + "=" * 80)
    print("RESULT:")
    print("=" * 80)
    print(json.dumps(result, indent=2, default=str))
    print("=" * 80)
    
    if result.get('success'):
        print("\n✅ Order created successfully!")
        print(f"   TXN ID: {result.get('txn_id')}")
        print(f"   Redirect URL: {result.get('redirect_url')}")
        return True
    else:
        print(f"\n❌ Order creation failed: {result.get('error')}")
        return False

if __name__ == "__main__":
    success = test_create_order()
    sys.exit(0 if success else 1)
