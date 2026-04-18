#!/usr/bin/env python3
"""
Simple test for Paytouchpayin API integration
Tests the direct API call to verify token and configuration
"""

import requests
import json
import time

# Configuration
BASE_URL = "https://dashboard.shreefintechsolutions.com"
TOKEN = "izrfvcnddMzlf5B142yDH4PDkkoDUMPP"

def test_dynamic_qr():
    """Test Dynamic QR generation with the API"""
    
    url = f"{BASE_URL}/api/payin/dynamic-qr-simple"
    
    # Generate unique transaction ID
    txn_id = f"TEST{int(time.time())}"
    
    # Prepare request payload (exactly as per API docs - Updated 2026)
    payload = {
        "token": TOKEN,
        "mobile": "9876543210",
        "amount": 20,  # Send as number, not string
        "txnid": txn_id,
        "name": "Test User"
    }
    
    print("=" * 80)
    print("TESTING PAYTOUCHPAYIN DYNAMIC QR API (Updated 2026)")
    print("=" * 80)
    print(f"\n📤 Request URL: {url}")
    print(f"📦 Request Payload:")
    print(json.dumps(payload, indent=2))
    
    try:
        headers = {'Content-Type': 'application/json'}
        response = requests.post(url, json=payload, headers=headers, timeout=30)
        
        print(f"\n📥 Response Status: {response.status_code}")
        print(f"📥 Response Body:")
        print(response.text)
        
        if response.status_code == 200:
            response_data = response.json()
            print(f"\n📊 Parsed Response:")
            print(json.dumps(response_data, indent=2))
            
            if response_data.get('status') == 'SUCCESS':
                print(f"\n✅ SUCCESS!")
                print(f"   TXN ID: {response_data['data'].get('txnid')}")
                print(f"   API TXN ID: {response_data['data'].get('apitxnid')}")
                print(f"   Amount: {response_data['data'].get('amount')}")
                print(f"   UPI String: {response_data['data'].get('upi_string')[:80]}...")
                print(f"   Expire At: {response_data['data'].get('expire_at')}")
                return True
            else:
                print(f"\n❌ FAILED: {response_data.get('message')}")
                return False
        else:
            print(f"\n❌ HTTP Error: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"\n❌ Exception: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("\n🚀 Starting Paytouchpayin API Test\n")
    
    success = test_dynamic_qr()
    
    print("\n" + "=" * 80)
    if success:
        print("✅ Test PASSED - API is working correctly")
    else:
        print("❌ Test FAILED - Check the error messages above")
    print("=" * 80)
