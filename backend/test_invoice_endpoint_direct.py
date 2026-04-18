#!/usr/bin/env python3
"""
Test invoice endpoint directly with admin token
"""
import requests
import json

# Configuration
API_BASE_URL = "https://api.moneystake.in/api"
ADMIN_ID = "admin"  # Replace with your admin ID
ADMIN_PASSWORD = "Admin@123"  # Replace with your admin password

# Transaction ID to test
TXN_ID = "VV_GROS_900000001_PA79B2619AB4C0CD5_20260414173319"

def test_invoice_endpoint():
    """Test the invoice creation endpoint"""
    
    print("=" * 80)
    print("TESTING INVOICE ENDPOINT")
    print("=" * 80)
    
    # Step 1: Login to get admin token
    print("\n1. Logging in as admin...")
    login_response = requests.post(
        f"{API_BASE_URL}/admin/login",
        json={
            "adminId": ADMIN_ID,
            "password": ADMIN_PASSWORD
        },
        headers={"Content-Type": "application/json"}
    )
    
    print(f"Login Status: {login_response.status_code}")
    
    if login_response.status_code != 200:
        print(f"❌ Login failed: {login_response.text}")
        return
    
    login_data = login_response.json()
    if not login_data.get('success'):
        print(f"❌ Login failed: {login_data.get('message')}")
        return
    
    token = login_data.get('token')
    print(f"✓ Login successful")
    print(f"Token: {token[:20]}...")
    
    # Step 2: Call invoice endpoint
    print(f"\n2. Creating invoice for transaction: {TXN_ID}")
    invoice_response = requests.post(
        f"{API_BASE_URL}/payin/admin/create-invoice/{TXN_ID}",
        json={},  # Send empty JSON body
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {token}"
        }
    )
    
    print(f"Invoice Status: {invoice_response.status_code}")
    print(f"Response Headers: {dict(invoice_response.headers)}")
    print(f"\nResponse Body:")
    print(invoice_response.text)
    
    # Try to parse as JSON
    try:
        response_data = invoice_response.json()
        print(f"\nParsed JSON:")
        print(json.dumps(response_data, indent=2))
        
        if response_data.get('success'):
            print("\n✓ Invoice created successfully!")
        else:
            print(f"\n❌ Invoice creation failed: {response_data.get('message')}")
    except Exception as e:
        print(f"\n❌ Failed to parse response as JSON: {e}")
    
    print("=" * 80)

if __name__ == "__main__":
    test_invoice_endpoint()
