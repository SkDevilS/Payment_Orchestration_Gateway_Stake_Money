"""
Test script for Merchant Wallet Summary API
Run this after restarting the backend to verify the endpoint is working
"""

import requests
import json

# Configuration
BASE_URL = "http://localhost:5000"
ADMIN_LOGIN_URL = f"{BASE_URL}/api/admin/login"
MERCHANT_WALLET_SUMMARY_URL = f"{BASE_URL}/api/admin/merchant-wallet-summary"

# Test credentials (update these with your actual admin credentials)
ADMIN_ID = "admin"
ADMIN_PASSWORD = "admin123"  # Update this

# Test merchant ID (update with an actual merchant ID from your database)
TEST_MERCHANT_ID = "TEST1234"  # Update this

def test_merchant_wallet_summary():
    """Test the merchant wallet summary endpoint"""
    
    print("=" * 60)
    print("Testing Merchant Wallet Summary API")
    print("=" * 60)
    
    # Step 1: Login as admin
    print("\n1. Logging in as admin...")
    login_response = requests.post(ADMIN_LOGIN_URL, json={
        "adminId": ADMIN_ID,
        "password": ADMIN_PASSWORD
    })
    
    if login_response.status_code != 200:
        print(f"❌ Login failed: {login_response.status_code}")
        print(f"Response: {login_response.text}")
        return
    
    login_data = login_response.json()
    if not login_data.get('success'):
        print(f"❌ Login failed: {login_data.get('message')}")
        return
    
    token = login_data.get('token')
    print(f"✅ Login successful! Token: {token[:20]}...")
    
    # Step 2: Test merchant wallet summary without date filter
    print(f"\n2. Testing merchant wallet summary for {TEST_MERCHANT_ID}...")
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    summary_response = requests.get(
        f"{MERCHANT_WALLET_SUMMARY_URL}/{TEST_MERCHANT_ID}",
        headers=headers
    )
    
    print(f"Status Code: {summary_response.status_code}")
    
    if summary_response.status_code == 200:
        summary_data = summary_response.json()
        print("✅ API call successful!")
        print("\nResponse Data:")
        print(json.dumps(summary_data, indent=2))
    else:
        print(f"❌ API call failed: {summary_response.status_code}")
        print(f"Response: {summary_response.text}")
        return
    
    # Step 3: Test with date filters
    print(f"\n3. Testing with date filters...")
    summary_response_filtered = requests.get(
        f"{MERCHANT_WALLET_SUMMARY_URL}/{TEST_MERCHANT_ID}",
        headers=headers,
        params={
            "from_date": "2024-01-01",
            "to_date": "2024-12-31"
        }
    )
    
    print(f"Status Code: {summary_response_filtered.status_code}")
    
    if summary_response_filtered.status_code == 200:
        filtered_data = summary_response_filtered.json()
        print("✅ Filtered API call successful!")
        print("\nFiltered Response Data:")
        print(json.dumps(filtered_data, indent=2))
    else:
        print(f"❌ Filtered API call failed: {summary_response_filtered.status_code}")
        print(f"Response: {summary_response_filtered.text}")
    
    print("\n" + "=" * 60)
    print("Test completed!")
    print("=" * 60)

if __name__ == "__main__":
    print("\n⚠️  IMPORTANT: Update the following variables before running:")
    print(f"   - ADMIN_PASSWORD (currently: {ADMIN_PASSWORD})")
    print(f"   - TEST_MERCHANT_ID (currently: {TEST_MERCHANT_ID})")
    print("\nPress Enter to continue or Ctrl+C to cancel...")
    input()
    
    try:
        test_merchant_wallet_summary()
    except requests.exceptions.ConnectionError:
        print("\n❌ Error: Could not connect to backend server")
        print("   Make sure the backend is running on http://localhost:5000")
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
