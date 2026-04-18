#!/usr/bin/env python3
"""
Test PayTouch2 payout callback processing
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import requests
import json

def test_payout_callback():
    """Test the payout callback endpoint"""
    print("=" * 80)
    print("TESTING PAYTOUCH2 PAYOUT CALLBACK")
    print("=" * 80)
    
    # Test callback data (modify with actual values)
    callback_data = {
        'transaction_id': 'TEST_PG_TXN_123',  # Replace with actual pg_txn_id from your payout
        'external_ref': 'TEST_REF_123',  # Replace with actual reference_id
        'status': 'SUCCESS',  # or 'FAILED', 'PENDING', 'PROCESSING'
        'utr_no': 'UTR123456789',
        'amount': '100.00',
        'message': 'Transaction successful'
    }
    
    print("\n1. Test Callback Data:")
    print(json.dumps(callback_data, indent=2))
    
    # Test locally first
    url = 'http://localhost:5000/api/callback/paytouch2/payout'
    
    print(f"\n2. Sending callback to: {url}")
    
    try:
        response = requests.post(
            url,
            json=callback_data,
            headers={'Content-Type': 'application/json'},
            timeout=10
        )
        
        print(f"\n3. Response Status: {response.status_code}")
        print(f"4. Response Body:")
        print(json.dumps(response.json(), indent=2))
        
        if response.status_code == 200:
            print("\n✓ Callback processed successfully!")
        else:
            print(f"\n✗ Callback failed with status {response.status_code}")
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n" + "=" * 80)
    print("INSTRUCTIONS:")
    print("=" * 80)
    print("1. Update the callback_data above with actual transaction details")
    print("2. Check the payout_transactions table for the transaction")
    print("3. Verify the pg_txn_id or reference_id matches")
    print("4. Check gunicorn logs: sudo journalctl -u gunicorn -f")

if __name__ == '__main__':
    test_payout_callback()
