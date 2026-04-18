"""
Test script for checking payout status by order_id endpoint
"""
import requests
import json

# Configuration
BASE_URL = "http://localhost:5000"  # Update with your backend URL
LOGIN_ENDPOINT = f"{BASE_URL}/api/auth/login"
CHECK_STATUS_ENDPOINT = f"{BASE_URL}/api/payout/client/check-status-by-order-id"

# Test merchant credentials (update with actual test credentials)
MERCHANT_EMAIL = "test@merchant.com"
MERCHANT_PASSWORD = "testpassword"

# Test order_id (update with actual order_id from your database)
TEST_ORDER_ID = "ORD20260403123456ABCD1234"


def login_merchant():
    """Login and get JWT token"""
    print("Logging in merchant...")
    response = requests.post(LOGIN_ENDPOINT, json={
        "email": MERCHANT_EMAIL,
        "password": MERCHANT_PASSWORD
    })
    
    if response.status_code == 200:
        data = response.json()
        token = data.get('access_token')
        print(f"✓ Login successful")
        return token
    else:
        print(f"✗ Login failed: {response.text}")
        return None


def check_payout_status(token, order_id):
    """Check payout status using order_id"""
    print(f"\nChecking payout status for order_id: {order_id}")
    
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    response = requests.get(f"{CHECK_STATUS_ENDPOINT}/{order_id}", headers=headers)
    
    print(f"\nResponse Status: {response.status_code}")
    print(f"Response Body:")
    print(json.dumps(response.json(), indent=2))
    
    if response.status_code == 200:
        data = response.json()
        if data.get('success'):
            payout_data = data.get('data', {})
            print("\n" + "="*60)
            print("PAYOUT STATUS DETAILS")
            print("="*60)
            print(f"Transaction ID: {payout_data.get('txn_id')}")
            print(f"Order ID: {payout_data.get('order_id')}")
            print(f"Reference ID: {payout_data.get('reference_id')}")
            print(f"Status: {payout_data.get('status')}")
            print(f"Bank UTR: {payout_data.get('utr') or 'Not available yet'}")
            print(f"Amount: ₹{payout_data.get('amount')}")
            print(f"PG Partner: {payout_data.get('pg_partner')}")
            print(f"Created At: {payout_data.get('created_at')}")
            print(f"Completed At: {payout_data.get('completed_at') or 'Not completed yet'}")
            print("="*60)
            return True
    
    return False


def main():
    print("="*60)
    print("PAYOUT STATUS CHECK BY ORDER_ID - TEST SCRIPT")
    print("="*60)
    
    # Step 1: Login
    token = login_merchant()
    if not token:
        print("\n✗ Test failed: Could not login")
        return
    
    # Step 2: Check payout status
    success = check_payout_status(token, TEST_ORDER_ID)
    
    if success:
        print("\n✓ Test completed successfully!")
    else:
        print("\n✗ Test failed!")


if __name__ == "__main__":
    main()
