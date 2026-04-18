#!/usr/bin/env python3
"""
Test Paytouchpayin callback forwarding
Simulates a callback from Paytouchpayin to test merchant callback forwarding
"""

import requests
import json

# Your backend URL
BACKEND_URL = "api.moneystake.in"  # Change if different
CALLBACK_ENDPOINT = f"{BACKEND_URL}/api/callback/paytouch2/payout"

# Sample SUCCESS callback data (from Paytouchpayin API docs)
# IMPORTANT: Use the actual transaction ID that has a callback URL
success_callback = {
    "status": "success",
    "txnid": "PTPIN17745546052140",  # This transaction has callback URL set
    "apitxnid": "DQR3281774329123961",
    "amount": 100.24,
    "charge": 0.24,
    "utr": "608373377074",
    "name": "test@upi",
    "mobile": "9876543210",
    "product": "dynamicqrpayin",
    "remark": "Dynamic QR Payin",
    "status_text": "success",
    "created_at": "2026-03-27 10:42:03",
    "updated_at": []
}

def test_callback(callback_data, callback_type="SUCCESS"):
    """Test callback forwarding"""
    
    print("=" * 80)
    print(f"TESTING PAYTOUCHPAYIN {callback_type} CALLBACK")
    print("=" * 80)
    print(f"\n📤 Sending callback to: {CALLBACK_ENDPOINT}")
    print(f"📦 Callback data:")
    print(json.dumps(callback_data, indent=2))
    
    try:
        response = requests.post(
            CALLBACK_ENDPOINT,
            json=callback_data,
            headers={'Content-Type': 'application/json'},
            timeout=30
        )
        
        print(f"\n📥 Response Status: {response.status_code}")
        print(f"📥 Response Body:")
        try:
            print(json.dumps(response.json(), indent=2))
        except:
            print(response.text)
        
        if response.status_code == 200:
            print(f"\n✅ {callback_type} callback processed successfully")
            print(f"\n🔍 Now check callback_logs table to see if callback was forwarded")
            print(f"   Run: python3 check_callback_logs.py")
            return True
        else:
            print(f"\n❌ {callback_type} callback failed")
            return False
            
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("\n🚀 Paytouchpayin Callback Test\n")
    print("📋 Testing with transaction: PTPIN17745546052140")
    print("📋 This transaction has callback URL: https://webhook.site/c4aeb4b0-a50a-453e-9114-b85c3a87ba7f")
    print()
    
    # Test SUCCESS callback
    test_callback(success_callback, "SUCCESS")

